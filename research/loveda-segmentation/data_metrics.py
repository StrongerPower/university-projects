from pathlib import Path
import numpy as np
from PIL import Image
import torch

from model import CLASSES

MEAN = torch.tensor([0.485, 0.456, 0.406])[:,None,None]
STD = torch.tensor([0.229, 0.224, 0.225])[:,None,None]
PALETTE = np.array([[255,255,255],[255,0,0],[255,255,0],[0,0,255],[159,129,183],[0,255,0],[255,195,128]],dtype=np.uint8)


def records(root, split, labelled=True):
    items = []
    for domain in ('Rural','Urban'):
        folder = Path(root) / split / domain
        paths = sorted((folder / 'images_png').glob('*.png'), key=lambda p: int(p.stem))
        if not paths:
            raise ValueError(f'Empty data directory: {folder}/images_png')
        if labelled and {p.name for p in paths} != {p.name for p in (folder/'masks_png').glob('*.png')}:
            raise ValueError(f'Image/mask filenames differ in {folder}')
        for p in paths:
            items.append((domain, p.stem, p, folder/'masks_png'/p.name))
    return items


def tensor_image(img):
    arr = np.array(img.convert('RGB'), dtype=np.float32) / 255
    return (torch.from_numpy(arr).permute(2,0,1) - MEAN) / STD


def target_array(mask):
    a = np.array(mask)
    if a.ndim != 2 or np.any((a < 0) | (a > 7)):
        raise ValueError('Expected a single-channel native LoveDA mask with values 0..7.')
    return np.where(a == 0, 255, a.astype(np.int16) - 1).astype(np.uint8)


def read_pair(record, side=None):
    with Image.open(record[2]) as src, Image.open(record[3]) as lab:
        if src.size != lab.size:
            raise ValueError(f'Dimensions differ for {record[2]}')
        image = src.convert('RGB')
        mask = lab.copy()
    if side:
        image = image.resize((side,side), Image.Resampling.BILINEAR)
        mask = mask.resize((side,side), Image.Resampling.NEAREST)
    return image, mask


def confusion(target, pred):
    t, p = np.asarray(target), np.asarray(pred)
    if t.shape != p.shape:
        raise ValueError('Shape mismatch')
    if not np.all((t == 255) | ((t >= 0) & (t < 7))) or not np.all((p >= 0) & (p < 7)):
        raise ValueError('Invalid class ID')
    valid = t != 255
    return np.bincount(7*t[valid].astype('int64') + p[valid], minlength=49).reshape(7,7)


def metrics(cm):
    cm = np.asarray(cm, dtype=np.float64)
    tp, support, predicted = cm.diagonal(), cm.sum(1), cm.sum(0)
    def ratio(n,d):
        return np.divide(n,d,out=np.full_like(n,np.nan),where=d>0)
    iou = ratio(tp,support+predicted-tp)
    f1 = ratio(2*tp,support+predicted)
    def optional(x):
        return None if not np.isfinite(x) else float(x)
    return {'mIoU': optional(np.mean(iou[np.isfinite(iou)])) if np.isfinite(iou).any() else None,
            'OA': optional(tp.sum()/cm.sum()) if cm.sum() else None,
            'mF1': optional(np.mean(f1[np.isfinite(f1)])) if np.isfinite(f1).any() else None,
            'IoU': dict(zip(CLASSES,map(optional,iou))), 'F1':dict(zip(CLASSES,map(optional,f1))),
            'valid_pixels': int(cm.sum()), 'support':list(map(int,support))}
