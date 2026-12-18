"""Re-score every saved prediction, verify data hashes and compute paired scene-stratified intervals."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image
from model import CLASSES
from data_metrics import confusion,metrics,records,read_pair,target_array
from pilot import write_json


def mious(batch):
    batch=np.asarray(batch,dtype=float)
    hit=np.diagonal(batch,axis1=-2,axis2=-1);union=batch.sum(-1)+batch.sum(-2)-hit
    ratio=np.divide(hit,union,out=np.full_like(hit,np.nan),where=union>0)
    return np.nanmean(ratio,axis=-1)


def paired_ci(a,b,domains,n=2000):
    rng=np.random.default_rng(20261202)
    groups=[np.flatnonzero(np.array(domains)==dom) for dom in ('Rural','Urban')]
    choices=np.concatenate([rng.choice(g,(n,len(g)),replace=True) for g in groups],axis=1)
    # a,b axes: seed, image, truth class, prediction class.
    deltas=[]
    for ids in np.array_split(choices,20):
        ap=a[:,ids].sum(2);bp=b[:,ids].sum(2)
        deltas.extend((mious(bp)-mious(ap)).mean(0).tolist())
    return list(map(float,np.quantile(deltas,[.025,.975])))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--data',type=Path,required=True)
    p.add_argument('--runs',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    with (a.data/'manifest.csv').open() as f:manifest=list(csv.DictReader(f))
    for rec in manifest:
        for kind,sub in [('image','images_png'),('mask','masks_png')]:
            path=a.data/rec['split']/rec['domain']/sub/(rec['id']+'.png')
            if hashlib.sha256(path.read_bytes()).hexdigest()!=rec[kind+'_sha256']:
                raise ValueError(f'Derivative hash mismatch: {path}')
    items=records(a.data,'Val');per_run={};rows=[];counts=0
    folders=sorted(f.parent for f in a.runs.glob('*/metrics.json'))
    if not folders:raise ValueError('No completed runs')
    for folder in folders:
        result=json.loads((folder/'metrics.json').read_text());cfg=result['config'];side=cfg['side']
        saved=json.loads((folder/'by_image.json').read_text());per_image=[]
        if len(saved)!=len(items):raise ValueError(f'Image count mismatch at {folder}')
        for record,logged in zip(items,saved):
            domain,ident=record[:2];_,m=read_pair(record,side)
            with Image.open(folder/'predictions'/f'{domain}_{ident}.png') as fp:pred=np.array(fp)
            cm=confusion(target_array(m),pred)
            if (domain,ident)!=(logged['domain'],logged['id']) or not np.array_equal(cm,logged['cm']):
                raise ValueError(f'Mismatch: {folder.name}/{ident}')
            per_image.append(cm);counts+=1
        per_run[(cfg['variant'],cfg['seed'])]=np.array(per_image)
        for dom in ('all','Rural','Urban'):
            selected=[m for m,r in zip(per_image,items) if dom=='all' or r[0]==dom]
            cm=np.sum(selected,0)
            if not np.array_equal(cm,result[dom]['cm']):raise ValueError(f'Aggregate mismatch: {folder}/{dom}')
            m=metrics(cm)
            for field in ('mIoU','OA','mF1'):
                if not np.isclose(m[field],result[dom][field],atol=1e-12,rtol=0):
                    raise ValueError(f'Logged scalar differs: {folder}/{dom}/{field}')
            rows.append({'variant':cfg['variant'],'seed':cfg['seed'],'domain':dom,'mIoU':m['mIoU'],
                         'OA':m['OA'],'mF1':m['mF1'],'valid_pixels':m['valid_pixels'],**m['IoU']})
    with (a.out/'per_run.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    variants=sorted({v for v,s in per_run})
    grouped={}
    for v in variants:
        grouped[v]={}
        for dom in ('all','Rural','Urban'):
            selected=[r for r in rows if r['variant']==v and r['domain']==dom]
            grouped[v][dom]={}
            for metric in ('mIoU','OA','mF1',*CLASSES):
                vals=[r[metric] for r in selected if r[metric] is not None]
                grouped[v][dom][metric]={'mean':float(np.mean(vals)) if vals else None,
                    'sd':float(np.std(vals,ddof=1)) if len(vals)>1 else None}
    seeds=sorted({s for v,s in per_run if v=='A0'}&{s for v,s in per_run if v=='A5'})
    if not seeds:raise ValueError('Paired A0 and A5 required')
    pairs=[np.stack([per_run[(v,s)] for s in seeds]) for v in ('A0','A5')]
    ci=paired_ci(*pairs,[r[0] for r in items])
    write_json(a.out/'summary.json',{'checked_prediction_maps':counts,'verified_files':len(manifest)*2,
          'paired_seeds':seeds,'bootstrap_replicates':2000,'paired_A5_minus_A0_CI95':ci,'groups':grouped})
    print(f'{len(manifest)*2} file hashes and {counts} prediction/mask pairs verified.')


if __name__=='__main__':main()
