"""Train a fixed-budget head on cached, frozen ResNet features; evaluate held-out images once."""
import argparse
import csv
import hashlib
import json
import platform
import random
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image
import torch
from torchvision import __version__ as vision_version
from model import ABLATIONS, MODELS, Encoder, SegHead, loss_fn
from data_metrics import confusion, metrics, read_pair, records, target_array, tensor_image


def write_json(path, obj):
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False) + '\n', encoding='utf-8')


def cache_features(encoder, items, side, device):
    values = [[],[],[],[]]
    with torch.no_grad():
        for k in range(0,len(items),4):
            batch = [read_pair(r,side) for r in items[k:k+4]]
            x = torch.stack([tensor_image(im) for im,_ in batch]).to(device)
            for group, feat in zip(values,encoder(x)):
                group.append(feat.detach().cpu().to(torch.float16))
            values[-1].append(torch.from_numpy(np.stack([target_array(m) for _,m in batch])))
    return tuple(torch.cat(g) for g in values)


def evaluate(head, cache, items, device, output=None):
    head.eval()
    matrices = []
    if output:
        output.mkdir(parents=True, exist_ok=True)
    with torch.inference_mode():
        for k in range(0,len(items),4):
            features = [a[k:k+4].to(device,dtype=torch.float32) for a in cache[:3]]
            truth = cache[3][k:k+4].numpy()
            pred = head(features,truth.shape[-2:]).argmax(1).cpu().numpy().astype('uint8')
            for i,(t,p) in enumerate(zip(truth,pred)):
                domain, ident = items[k+i][:2]
                matrices.append({'domain':domain,'id':ident,'cm':confusion(t,p).tolist()})
                if output:
                    Image.fromarray(p).save(output/f'{domain}_{ident}.png')
    return matrices


def summarize(matrices):
    result = {}
    for domain in ('all','Rural','Urban'):
        cm = np.sum([m['cm'] for m in matrices if domain == 'all' or m['domain']==domain],axis=0)
        result[domain] = {'cm':cm.tolist(),**metrics(cm)}
    return result


def run(variant, seed, train, val, items, args, encoder_params):
    folder = args.out / f'{variant}_{seed}'
    if (folder/'metrics.json').exists():
        raise FileExistsError(f'Run exists: {folder}. Use a new output or select another seed.')
    folder.mkdir(parents=True, exist_ok=True)
    torch.manual_seed(seed)
    head = SegHead(variant,args.width,args.rates).to(args.device)
    # Initialize corresponding layers identically even when a module is added.
    for name, mod in head.named_modules():
        if isinstance(mod,torch.nn.Conv2d):
            token = int.from_bytes(hashlib.sha256(f'{seed}:{name}'.encode()).digest()[:4], 'little')
            with torch.random.fork_rng(devices=[]):
                torch.manual_seed(token)
                mod.reset_parameters()
    generator = torch.Generator().manual_seed(seed)
    opt = torch.optim.AdamW(head.parameters(),lr=args.lr,weight_decay=0.0001)
    head.train()
    n = len(train[3])
    tic = time.perf_counter()
    with (folder/'loss.csv').open('w',newline='') as f:
        log = csv.writer(f); log.writerow(['step','loss','lr'])
        for step in range(args.steps):
            idx = torch.randint(n,(args.batch,),generator=generator)
            ys = train[3][idx].to(args.device,dtype=torch.long)
            features = [a[idx].to(args.device,dtype=torch.float32) for a in train[:3]]
            rate = args.lr * (1-step/args.steps)**0.9
            for g in opt.param_groups:
                g['lr'] = rate
            opt.zero_grad(set_to_none=True)
            loss = loss_fn(head(features,ys.shape[-2:]),ys,args.dice)
            loss.backward(); opt.step()
            log.writerow([step+1,float(loss.detach()),rate])
    elapsed = time.perf_counter()-tic
    config = {'variant':variant,'seed':seed,'steps':args.steps,'batch':args.batch,'side':args.side,
              'rates':args.rates,'width':args.width,'depth':args.depth,'encoder_frozen':True,'lr':args.lr,
              'dice':args.dice,'optimizer':'AdamW','weight_decay':0.0001,'poly':0.9}
    torch.save({'head':head.cpu().state_dict(),'config':config},folder/'head.pt')
    head.to(args.device)
    matrices = evaluate(head,val,items,args.device,folder/'predictions')
    write_json(folder/'by_image.json',matrices)
    result = {'config':config,'head_params':sum(p.numel() for p in head.parameters()),
              'encoder_params':encoder_params,'train_seconds':elapsed,**summarize(matrices)}
    write_json(folder/'metrics.json',result)
    print(variant,seed,'mIoU',round(result['all']['mIoU'],5),'train seconds',round(elapsed,1),flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,required=True);p.add_argument('--weights',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--variants',nargs='+',choices=MODELS,default=list(ABLATIONS))
    p.add_argument('--seeds',nargs='+',type=int,default=[17,29,43]);p.add_argument('--steps',type=int,default=240)
    p.add_argument('--side',type=int,default=192);p.add_argument('--width',type=int,default=32)
    p.add_argument('--depth',type=int,choices=[50,101],default=101)
    p.add_argument('--batch',type=int,default=4);p.add_argument('--lr',type=float,default=.001)
    p.add_argument('--rates',type=int,nargs=3,default=[2,4,6]);p.add_argument('--dice',type=float,default=.5)
    p.add_argument('--threads',type=int,default=4);p.add_argument('--device',default='cpu')
    args=p.parse_args(); args.out.mkdir(parents=True,exist_ok=True)
    torch.set_num_threads(args.threads)
    random.seed(0); np.random.seed(0); torch.manual_seed(0)
    tr,va=records(args.data,'Train'),records(args.data,'Val')
    if {r[1] for r in tr} & {r[1] for r in va}:
        raise ValueError('Tile IDs occur in both splits')
    encoder=Encoder(args.depth,args.weights).eval().to(args.device)
    metadata={'python':sys.version.split()[0],'torch':str(torch.__version__),'torchvision':vision_version,
              'numpy':np.__version__,'platform':platform.platform(),'device':args.device,'threads':args.threads,
              'weights_sha256':hashlib.sha256(args.weights.read_bytes()).hexdigest(),
              'training_ids':[f'{r[0]}/{r[1]}' for r in tr],'validation_ids':[f'{r[0]}/{r[1]}' for r in va]}
    write_json(args.out/'environment.json',metadata)
    print('Encoding',len(tr),'+',len(va),'images',flush=True)
    tc=cache_features(encoder,tr,args.side,args.device); vc=cache_features(encoder,va,args.side,args.device)
    enc=sum(p.numel() for p in encoder.parameters())
    for seed in args.seeds:
        for variant in args.variants:
            run(variant,seed,tc,vc,va,args,enc)


if __name__=='__main__':
    main()
