"""Rebuild every archived pilot prediction from its encoder and trained head."""
import argparse
import csv
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image
import torch

from data_metrics import records
from model import Encoder, SegHead
from pilot import cache_features, evaluate


def replay(evidence, output):
    if output.exists():
        raise FileExistsError(f'Please choose a new CSV: {output}')
    output.parent.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(4)
    images = records(evidence / 'LoveDA子集', 'Val')
    features = {}
    backbone = {50: 'resnet50-0676ba61.pth', 101: 'resnet101-63fe2227.pth'}
    rows = []
    for experiment in ('重复训练', '仅交叉熵', 'ResNet50对照'):
        for path in sorted((evidence / experiment).glob('*/head.pt')):
            checkpoint = torch.load(path, map_location='cpu', weights_only=True)
            config = checkpoint['config']
            key = (config['depth'], config['side'])
            if key not in features:
                encoder = Encoder(key[0], evidence / backbone[key[0]]).eval()
                features[key] = cache_features(encoder, images, key[1], 'cpu')
            head = SegHead(config['variant'], config['width'], config['rates'])
            head.load_state_dict(checkpoint['head'])
            with TemporaryDirectory() as temp:
                directory = Path(temp)
                evaluate(head, features[key], images, 'cpu', directory)
                for domain, ident, *_ in images:
                    name = f'{domain}_{ident}.png'
                    with Image.open(directory / name) as a, Image.open(path.parent / 'predictions' / name) as b:
                        new, archived = np.asarray(a), np.asarray(b)
                        if new.shape != archived.shape:
                            raise ValueError(f'Inconsistent raster size: {name}')
                        different = int(np.count_nonzero(new != archived))
                        rows.append((experiment, path.parent.name, domain, ident, new.size, different))
    if len(rows) != 39 * 32:
        raise ValueError(f'Expected 1248 masks, found {len(rows)}')
    with output.open('x', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(('experiment', 'model_seed', 'domain', 'image_id', 'pixels', 'different_pixels'))
        writer.writerows(rows)
    different = sum(row[-1] for row in rows)
    print(f'已从权重重新推理 {len(rows)} 幅，核对 {sum(row[-2] for row in rows):,} 个像素，差异 {different:,} 个。')
    if different:
        raise SystemExit('结果有差异。请查阅输出的逐图 CSV，并核对 PyTorch 版本、处理器和运算精度。')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    replay(Path(__file__).resolve().parent.parent / '05_实验凭证', args.out)
