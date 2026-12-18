"""End-to-end full-resolution training, overlapping-window validation and test export."""
import argparse
import csv
import json
import os
import random
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps
import torch
from torch.nn import functional as F
from model import MODELS, Encoder, SegHead, loss_fn
from data_metrics import records, read_pair, target_array, tensor_image, confusion
from pilot import write_json, summarize


def window_offsets(length, tile, stride):
    if not 0 < stride <= tile:
        raise ValueError('Stride must be positive and no larger than tile')
    stop=max(0,length-tile)
    return sorted(set(list(range(0,stop+1,stride))+[stop]))


@torch.inference_mode()
def sliding(im, encoder, head, tile, stride, device):
    w,h=im.size
    source=tensor_image(im).unsqueeze(0).to(device)
    scores=torch.zeros(7,h,w,device=device); count=torch.zeros(h,w,device=device)
    for y in window_offsets(h,tile,stride):
        for x in window_offsets(w,tile,stride):
            patch=source[:,:,y:y+tile,x:x+tile]
            ph,pw=patch.shape[-2:]
            patch=F.pad(patch,(0,tile-pw,0,tile-ph))
            scores[:,y:y+ph,x:x+pw]+=head(encoder(patch),(tile,tile))[0,:,:ph,:pw]
            count[y:y+ph,x:x+pw]+=1
    if count.min().item()<1:
        raise RuntimeError('Uncovered pixel')
    return (scores/count).argmax(0).cpu().numpy().astype('uint8')


def training_pair(record,tile,rng):
    im,mask=read_pair(record)
    factor=rng.uniform(0.5,2.0); w,h=im.size
    size=(max(1,round(w*factor)),max(1,round(h*factor)))
    im=im.resize(size,Image.Resampling.BILINEAR); mask=mask.resize(size,Image.Resampling.NEAREST)
    pad=(0,0,max(0,tile-size[0]),max(0,tile-size[1]))
    im=ImageOps.expand(im,pad);mask=ImageOps.expand(mask,pad,fill=0)
    x=rng.randint(0,im.width-tile);y=rng.randint(0,im.height-tile);box=(x,y,x+tile,y+tile)
    im=im.crop(box);mask=mask.crop(box)
    if rng.random()<0.5:
        im=ImageOps.mirror(im);mask=ImageOps.mirror(mask)
    for _ in range(rng.randrange(4)):
        im=im.transpose(Image.Transpose.ROTATE_90);mask=mask.transpose(Image.Transpose.ROTATE_90)
    return tensor_image(im),torch.from_numpy(target_array(mask)).long()


def atomic_checkpoint(payload,path):
    tmp=path.with_suffix('.tmp')
    torch.save(payload,tmp);os.replace(tmp,path)


def train(args):
    if args.steps<=0 or args.batch<2:
        raise ValueError('Use at least two training examples per batch and a positive step count.')
    args.out.mkdir(parents=True,exist_ok=True)
    output=args.out/'checkpoint.pt'
    if output.exists() and not args.resume:
        raise FileExistsError('Run exists. Use --resume or a new --out.')
    cfg={'variant':args.variant,'depth':args.depth,'width':args.width,'rates':args.rates,'tile':args.tile,
         'steps':args.steps,'batch':args.batch,'lr':args.lr,'dice':args.dice,'seed':args.seed}
    torch.manual_seed(args.seed);rng=random.Random(args.seed)
    tr=records(args.data,'Train');va=records(args.data,'Val')
    if {r[1] for r in tr} & {r[1] for r in va}:
        raise ValueError('Train and Val IDs overlap')
    if args.resume:
        ck=torch.load(output,map_location='cpu',weights_only=True)
        if cfg!=ck['config'] or ck['training_ids']!=[i[1] for i in tr]:
            raise ValueError('Resume configuration or training IDs changed.')
    elif not args.weights:
        raise ValueError('Supply an ImageNet initialization with --weights')
    enc=Encoder(args.depth,None if args.resume else args.weights).to(args.device)
    head=SegHead(args.variant,args.width,args.rates).to(args.device)
    opt=torch.optim.SGD(list(enc.parameters())+list(head.parameters()),lr=args.lr,momentum=.9,weight_decay=.0001)
    amp=args.device.startswith('cuda')
    scaler=torch.amp.GradScaler('cuda',enabled=amp)
    first=0
    if args.resume:
        enc.load_state_dict(ck['encoder']);head.load_state_dict(ck['head']);opt.load_state_dict(ck['optimizer'])
        first=ck['step'];rng.setstate(ck['rng']);scaler.load_state_dict(ck['scaler'])
    if first==0 and not args.resume:
        write_json(args.out/'protocol.json',cfg)
    # Each checkpoint commits its loss history; resume rewrites the CSV from that state.
    history=ck['history'] if args.resume else []
    for step in range(first,args.steps):
        batch=[training_pair(tr[rng.randrange(len(tr))],args.tile,rng) for _ in range(args.batch)]
        x,y=[torch.stack(a).to(args.device) for a in zip(*batch)]
        for group in opt.param_groups:
            group['lr']=args.lr*(1-step/args.steps)**.9
        opt.zero_grad(set_to_none=True)
        with torch.autocast(device_type='cuda' if amp else 'cpu',enabled=amp):
            loss=loss_fn(head(enc(x),y.shape[-2:]),y,args.dice)
        scaler.scale(loss).backward();scaler.step(opt);scaler.update()
        history.append([step+1,float(loss.detach()),opt.param_groups[0]['lr']])
        if (step+1)%args.save_every==0 or step+1==args.steps:
            atomic_checkpoint({'encoder':enc.state_dict(),'head':head.state_dict(),'config':cfg,
                               'optimizer':opt.state_dict(),'scaler':scaler.state_dict(),'rng':rng.getstate(),
                               'step':step+1,'history':history,'training_ids':[r[1] for r in tr]},output)
            with (args.out/'loss.csv').open('w',newline='') as f:
                writer=csv.writer(f);writer.writerow(['step','loss','lr']);writer.writerows(history)
            print('Saved',step+1,flush=True)


def evaluate(args):
    ck=torch.load(args.checkpoint,map_location='cpu',weights_only=True);cfg=ck['config']
    enc=Encoder(cfg['depth']);enc.load_state_dict(ck['encoder']);enc.to(args.device).eval()
    head=SegHead(cfg['variant'],cfg['width'],cfg['rates']);head.load_state_dict(ck['head']);head.to(args.device).eval()
    test=args.command=='test';split='Test' if test else 'Val'
    items=records(args.data,split,not test)
    if test and (len(items)!=1796 or {r[1] for r in items}!={str(i) for i in range(4191,5987)}):
        raise ValueError('Official test export requires all original filenames 4191.png through 5986.png.')
    if {r[1] for r in items}&set(ck['training_ids']):
        raise ValueError('Evaluation IDs overlap training IDs')
    if args.out.exists() and any(args.out.iterdir()):
        raise ValueError('Select a new evaluation output folder.')
    args.out.mkdir(parents=True,exist_ok=True)
    matrices=[];pred_dir=args.out/'predictions';pred_dir.mkdir()
    for record in items:
        domain,ident,img,mask=record
        with Image.open(img) as im:
            if test and im.size!=(1024,1024):
                raise ValueError(f'Test image has unexpected resolution: {ident}')
            pred=sliding(im.convert('RGB'),enc,head,cfg['tile'],args.stride,args.device)
        Image.fromarray(pred).save(pred_dir/f'{ident}.png')
        if not test:
            with Image.open(mask) as m:
                matrices.append({'domain':domain,'id':ident,'cm':confusion(target_array(m),pred).tolist()})
    if test:
        with zipfile.ZipFile(args.out/'submission.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
            for path in sorted(pred_dir.glob('*.png')):
                z.write(path,path.name)
    else:
        write_json(args.out/'by_image.json',matrices);write_json(args.out/'metrics.json',summarize(matrices))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('command',choices=['train','val','test'])
    p.add_argument('--data',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--checkpoint',type=Path);p.add_argument('--weights',type=Path);p.add_argument('--resume',action='store_true')
    p.add_argument('--device',default='cuda' if torch.cuda.is_available() else 'cpu')
    p.add_argument('--variant',choices=MODELS,default='A0');p.add_argument('--depth',type=int,choices=[50,101],default=101)
    p.add_argument('--width',type=int,default=256);p.add_argument('--rates',type=int,nargs=3,default=[6,12,18])
    p.add_argument('--tile',type=int,default=512);p.add_argument('--stride',type=int,default=384)
    p.add_argument('--steps',type=int,default=40000);p.add_argument('--save-every',type=int,default=500)
    p.add_argument('--lr',type=float,default=.01);p.add_argument('--batch',type=int,default=8)
    p.add_argument('--seed',type=int,default=17);p.add_argument('--dice',type=float,default=.5)
    args=p.parse_args();torch.set_num_threads(4)
    if args.command=='train':
        train(args)
    elif args.checkpoint:
        evaluate(args)
    else:
        p.error('val/test requires --checkpoint')
