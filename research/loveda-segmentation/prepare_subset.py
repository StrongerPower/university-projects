"""Rebuild an equal-domain subset from official LoveDA ZIPs or Zenodo byte ranges."""
import argparse
import concurrent.futures
import csv
import hashlib
import io
import random
import re
import struct
import subprocess
import tempfile
import time
import zipfile
import zlib
from pathlib import Path

from PIL import Image

BASE = 'https://zenodo.org/records/5706578/files/'
DOMAINS = ('Rural', 'Urban')
SEED = 20261202


def get_range(url, span, limit, suffix=False):
    pieces = bytearray()
    current = span
    for attempt in range(10):
        cmd = ['curl', '--fail', '--silent', '--show-error', '--location', '--range', current,
               '--max-time', '85', '--max-filesize', str(limit - len(pieces)), url]
        result = subprocess.run(cmd, capture_output=True)
        if result.returncode == 0:
            pieces.extend(result.stdout)
            if suffix or len(pieces) == limit:
                return bytes(pieces)
        elif result.returncode == 28 and not suffix:
            pieces.extend(result.stdout)
        if not suffix:
            lo, hi = map(int, span.split('-'))
            if len(pieces) == limit:
                return bytes(pieces)
            current = f'{lo + len(pieces)}-{hi}'
        time.sleep(min(10, 1 + 2 * attempt))
    raise OSError(f'Cannot read range {span}: {url} ({result.stderr.decode(errors="replace")[:160]})')



class RemoteArchive:
    def __init__(self, split):
        self.url = BASE + split + '.zip'
        # The EOCD contains the central-directory offset and length.
        tail = get_range(self.url, '-64', 64, True)
        pos = tail.rfind(b'PK\x05\x06')
        _, _, _, _, _, length, start, _ = struct.unpack_from('<4s4H2LH', tail, pos)
        index = get_range(self.url, f'{start}-{start + length + 21}', length + 22)
        self.virtual = tempfile.TemporaryFile()
        self.virtual.seek(start)
        self.virtual.write(index)
        self.index = zipfile.ZipFile(self.virtual)

    def read(self, info):
        # The official files use short ZIP local extra fields; fetch the exact name and lengths.
        start = info.header_offset
        limit = min(info.compress_size + 1024, self.index.start_dir - start)
        block = get_range(self.url, f'{start}-{start + limit - 1}', limit)
        if block[:4] != b'PK\x03\x04':
            raise ValueError(f'Unexpected local header: {info.filename}')
        name_len, extra_len = struct.unpack_from('<HH', block, 26)
        offset = 30 + name_len + extra_len
        if block[30:30 + name_len].decode() != info.filename:
            raise ValueError(f'Filename mismatch: {info.filename}')
        data = block[offset:offset + info.compress_size]
        if info.compress_type == zipfile.ZIP_DEFLATED:
            data = zlib.decompress(data, -15)
        elif info.compress_type != zipfile.ZIP_STORED:
            raise ValueError(f'Unsupported ZIP compression: {info.compress_type}')
        if len(data) != info.file_size or zlib.crc32(data) != info.CRC:
            raise ValueError(f'CRC or size mismatch: {info.filename}')
        return data

    def close(self):
        self.index.close()
        self.virtual.close()


FIELDS = ['split','domain','id','side','image_member','image_original_crc32','image_original_bytes','image_sha256',
          'mask_member','mask_original_crc32','mask_original_bytes','mask_sha256']


def prepare(split, count, size, dest, local, workers, previous=()):
    archive = None if local else RemoteArchive(split)
    index = zipfile.ZipFile(local / (split + '.zip')) if local else archive.index
    reader = index.read if local else archive.read
    pattern = re.compile(r'(?:^|/)(Rural|Urban)/(images_png|masks_png)/(\d+)\.png$', re.I)
    files = {}
    for entry in index.infolist():
        match = pattern.search(entry.filename)
        if match:
            domain, kind, ident = match.groups()
            files[(domain.title(), ident, kind.lower())] = entry
    rows = []
    rng = random.Random(SEED + (split == 'Val'))
    for domain in DOMAINS:
        ids = sorted([k[1] for k in files if k[0] == domain and k[2] == 'images_png'], key=int)
        if len(ids) < count:
            raise ValueError(f'Too few image records in {split}/{domain}: {len(ids)}')
        for ident in sorted(rng.sample(ids, count), key=int):
            rows.append((domain, ident))

    known = {(r['domain'],r['id']):r for r in previous if r['split']==split}
    def convert(record):
        domain, ident = record
        result = [split, domain, ident, size]
        saved = known.get((domain, ident))
        if saved and int(saved['side']) == size:
            for tag,kind in [('image','images_png'),('mask','masks_png')]:
                path = dest/split/domain/kind/f'{ident}.png'
                info = files[(domain,ident,kind)]
                if not path.is_file() or saved[tag+'_original_crc32'] != f'{info.CRC:08x}':
                    break
                if hashlib.sha256(path.read_bytes()).hexdigest() != saved[tag+'_sha256']:
                    break
            else:
                return [saved[k] for k in FIELDS]
        for kind in ('images_png', 'masks_png'):
            info = files[(domain, ident, kind)]
            folder = dest / split / domain / kind
            folder.mkdir(parents=True, exist_ok=True)
            target = folder / f'{ident}.png'
            raw = reader(info)
            with Image.open(io.BytesIO(raw)) as source:
                if source.size != (1024, 1024):
                    raise ValueError(f'Unexpected source size: {info.filename}')
                if kind == 'images_png':
                    img = source.convert('RGB').resize((size, size), Image.Resampling.BILINEAR)
                else:
                    img = source.resize((size, size), Image.Resampling.NEAREST)
                img.save(target)
            result.extend([info.filename, f'{info.CRC:08x}', info.file_size, hashlib.sha256(target.read_bytes()).hexdigest()])
        return result
    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
            futures = [pool.submit(convert, row) for row in rows]
            results = []
            with (dest / (split + '.progress.csv')).open('a', newline='', encoding='utf-8') as f:
                w = csv.writer(f)
                if f.tell()==0: w.writerow(FIELDS)
                for task in concurrent.futures.as_completed(futures):
                    row = task.result()
                    w.writerow(row); f.flush()
                    results.append(row)
            results.sort(key=lambda r: (r[1],int(r[2])))
        return results
    finally:
        if archive:
            archive.close()
        else:
            index.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--archives', type=Path, help='directory with official Train.zip and Val.zip; default: Zenodo')
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--train-per-domain', type=int, default=36)
    ap.add_argument('--val-per-domain', type=int, default=16)
    ap.add_argument('--size', type=int, default=256)
    ap.add_argument('--workers', type=int, default=5)
    ap.add_argument('--resume',action='store_true',help='resume using verified local progress records')
    args = ap.parse_args()
    if args.out.exists() and any(args.out.iterdir()) and not args.resume:
        raise SystemExit('Choose a new, empty output directory.')
    args.out.mkdir(parents=True, exist_ok=True)
    previous = []
    if args.resume:
        for source in [args.out/'manifest.csv',*args.out.glob('*.progress.csv')]:
            if source.exists():
                with source.open() as f: previous.extend(csv.DictReader(f))
    configs = [('Train',args.train_per_domain),('Val',args.val_per_domain)]
    records = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        tasks = [pool.submit(prepare,k,n,args.size,args.out,args.archives,args.workers,previous) for k,n in configs]
        for task in tasks: records.extend(task.result())
    with (args.out / 'manifest.csv.tmp').open('w', newline='', encoding='utf-8') as fp:
        writer = csv.writer(fp)
        writer.writerow(FIELDS)
        writer.writerows(records)
    (args.out/'manifest.csv.tmp').replace(args.out/'manifest.csv')
    for k,_ in configs: (args.out/(k+'.progress.csv')).unlink(missing_ok=True)
    print(f'{len(records)} pairs saved to {args.out}')


if __name__ == '__main__':
    main()
