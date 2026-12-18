"""One-command audit of the supplied graduation project. Run from any directory."""
import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path


def run_script(code, name, args):
    cmd=[sys.executable,str(code/name),*map(str,args)]
    subprocess.run(cmd,check=True,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True,help='new directory for independent results')
    parser.add_argument('--replay', action='store_true', help='also regenerate all 1248 masks from the 39 heads')
    args=parser.parse_args();out=args.out.resolve()
    if out.exists() and any(out.iterdir()):
        raise ValueError('请选择一个新的输出目录，以保留已生成的结果。')
    out.mkdir(parents=True,exist_ok=True)
    code=Path(__file__).resolve().parent;evidence=code.parent/'05_实验凭证';data=evidence/'LoveDA子集'
    for filename,digest in [('resnet101-63fe2227.pth','63fe2227b86e8f1f2063f43a75c84d195911b6a0eace650907dd3dc62dd49a0a'),
                            ('resnet50-0676ba61.pth','0676ba61b6795bbe1773cffd859882e5e297624d384b6993f7c9e683e722fb8a')]:
        with (evidence/filename).open('rb') as f:
            h=hashlib.sha256()
            for block in iter(lambda:f.read(2**20),b''):h.update(block)
        if h.hexdigest()!=digest:raise ValueError('共享骨干权重校验失败：'+filename)
    run_script(code,'checks.py',[])
    total=0
    for runs,archived in [('重复训练','复核'),('仅交叉熵','仅交叉熵复核'),('ResNet50对照','ResNet50复核')]:
        dest=out/archived
        run_script(code,'audit.py',['--data',data,'--runs',evidence/runs,'--out',dest])
        expected=json.loads((evidence/archived/'summary.json').read_text())
        actual=json.loads((dest/'summary.json').read_text())
        if expected!=actual:raise ValueError('归档统计与独立复算不一致：'+runs)
        total+=actual['checked_prediction_maps']
    if args.replay:
        run_script(code,'replay.py',['--out',out/'权重逐图重推理.csv'])
    example=data/'Val/Urban/images_png/3550.png'
    run_script(code,'demo.py',['--image',example,'--head',evidence/'重复训练/A5_17/head.pt',
                              '--weights',evidence/'resnet101-63fe2227.pth','--out',out/'演示'])
    print(f'全部检查通过。模型骨干 2 份，预测 {total} 幅，演示影像 {example.stem}。')


if __name__=='__main__':main()
