"""Restore and check original PDFs, keeping page OCR independent from the files."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess as sp
import tempfile

MANIFEST = Path(__file__).resolve().parents[1]/'docs/sources.json'


def check(entry, root, fetch=False, ocr=False):
    out = root/'originals'
    out.mkdir(exist_ok=True, parents=True)
    path = out/entry['url'].rsplit('/', 1)[1]
    missing = not path.exists()
    if missing and fetch:
        data = sp.check_output(['curl', '-fsSL', '--proto', '=https', '--retry', '2',
                                '--max-time', '100', entry['url']])
    else:
        data = path.read_bytes()
    if sha256(data).hexdigest() != entry['sha256']:
        raise ValueError(f'Review source change: {path.name}')
    if missing:
        with path.open('xb') as f:
            f.write(data)
    if ocr and entry['scan']:
        dest = root/'ocr'/path.stem
        dest.mkdir(parents=True, exist_ok=True)
        for n in range(1, entry['pages']+1):
            text = dest/f'{n:04}.txt'
            if text.exists():
                continue
            with tempfile.TemporaryDirectory() as tmp:
                image = Path(tmp)/'page'
                sp.run(['pdftoppm','-singlefile','-scale-to','1900','-f',str(n),
                        '-png',str(path),str(image)], check=True)
                page = sp.check_output(['tesseract',str(image)+'.png','stdout','-l','eng'],
                                       env={**os.environ, 'OMP_THREAD_LIMIT':'1'}, stderr=sp.PIPE)
                text.write_bytes(page)
    return path.name


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('root', type=Path)
    parser.add_argument('--fetch',action='store_true')
    parser.add_argument('--ocr',action='store_true')
    args = parser.parse_args()
    os.umask(0o077)
    entries = json.loads(MANIFEST.read_text())
    with ThreadPoolExecutor(max_workers=3) as pool:
        print(len(list(pool.map(lambda e: check(e,args.root,args.fetch,args.ocr), entries))), 'verified')
