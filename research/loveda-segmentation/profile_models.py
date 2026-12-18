"""Batch-one, CPU-only forward timing and convolution MAC counting at a fixed input."""
import argparse
import platform
import statistics
import time
from pathlib import Path
import torch
from model import ABLATIONS,Encoder,SegHead
from pilot import write_json


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--side',type=int,default=512);p.add_argument('--width',type=int,default=256)
    p.add_argument('--repeat',type=int,default=7);p.add_argument('--threads',type=int,default=4)
    a=p.parse_args();torch.set_num_threads(a.threads);torch.manual_seed(17)
    x=torch.randn(1,3,a.side,a.side);enc=Encoder().eval()
    results=[]
    for name in ABLATIONS:
        head=SegHead(name,a.width).eval(); macs=[0]
        def measure(layer,inputs,out):
            kh,kw=layer.kernel_size
            macs[0]+=out.numel()*(layer.in_channels//layer.groups)*kh*kw
        handles=[m.register_forward_hook(measure) for net in (enc,head) for m in net.modules()
                 if isinstance(m,torch.nn.Conv2d)]
        with torch.inference_mode():
            head(enc(x),x.shape[-2:])
            for handle in handles:handle.remove()
            for _ in range(2):head(enc(x),x.shape[-2:])
            timings=[]
            for _ in range(a.repeat):
                tic=time.perf_counter();head(enc(x),x.shape[-2:]);timings.append(time.perf_counter()-tic)
        results.append({'name':name,'params':sum(v.numel() for m in (enc,head) for v in m.parameters()),
                        'conv_MAC':macs[0],'conv_FLOPs':2*macs[0],'seconds':timings,
                        'FPS':1/statistics.median(timings)})
    write_json(a.out,{'side':a.side,'width':a.width,'threads':a.threads,'device':'cpu',
                      'platform':platform.platform(),'repeats':a.repeat,'models':results})


if __name__=='__main__':main()
