"""Run the portable pilot checkpoint, optionally explain a class with segmentation Grad-CAM."""
import argparse
from pathlib import Path
import numpy as np
import torch
from PIL import Image
from model import Encoder,SegHead,resize,CLASSES
from data_metrics import PALETTE,tensor_image


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--image',type=Path,required=True);p.add_argument('--head',type=Path,required=True)
    p.add_argument('--weights',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--class-id',type=int,choices=range(7),default=2)
    a=p.parse_args()
    if a.out.exists() and any(a.out.iterdir()):
        raise ValueError('Choose an empty output directory for this prediction.')
    a.out.mkdir(parents=True,exist_ok=True);torch.set_num_threads(4)
    ck=torch.load(a.head,map_location='cpu',weights_only=True);cfg=ck['config']
    enc=Encoder(cfg['depth'],a.weights).eval();head=SegHead(cfg['variant'],cfg['width'],cfg['rates']).eval()
    head.load_state_dict(ck['head'])
    im=Image.open(a.image).convert('RGB').resize((cfg['side'],)*2,Image.Resampling.BILINEAR)
    with torch.no_grad():
        features=[t.to(torch.float16).float() for t in enc(tensor_image(im)[None])]
    features[-1].requires_grad_()
    logits=head(features,(cfg['side'],)*2);pred=logits.argmax(1)[0]
    region=(pred==a.class_id).detach()
    Image.fromarray(pred.numpy().astype('uint8')).save(a.out/'prediction_ids.png')
    colors=Image.fromarray(PALETTE[pred.numpy()])
    colors.save(a.out/'prediction_colors.png');Image.blend(im,colors,.45).save(a.out/'overlay.png')
    if not region.any():
        print('No predicted pixels for',CLASSES[a.class_id],'; no Grad-CAM created.')
        return
    score=logits[0,a.class_id][region].mean()
    grad,=torch.autograd.grad(score,features[-1])
    heat=(grad.mean((2,3),keepdim=True)*features[-1]).sum(1,keepdim=True).relu()
    heat=resize(heat,im.size[::-1])[0,0].detach().numpy()
    heat=(heat-heat.min())/max(float(heat.max()-heat.min()),1e-12)
    rgb=np.array(im).astype(float); warm=np.array([248,72,25])
    heatmap=rgb*(1-.65*heat[...,None])+warm*.65*heat[...,None]
    Image.fromarray(heatmap.astype('uint8')).save(a.out/f'gradcam_{CLASSES[a.class_id]}.png')
    print('Grad-CAM: mean class logit over',int(region.sum()),'predicted pixels.')


if __name__=='__main__':main()
