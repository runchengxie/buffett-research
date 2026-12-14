"""Package a Chinese offline research notebook with a dated retrieval exercise."""
import json
import os
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]


def build(folder):
    data=json.loads((ROOT/'docs/evidence.json').read_text())
    template=(ROOT/'templates/lab.zh-CN.html').read_text()
    folder.mkdir(exist_ok=True,parents=True)
    dest=folder/'lab.zh-CN.html'
    dest.write_text(template.replace('/*CARDS*/',json.dumps(data,ensure_ascii=False).replace('<',r'\u003c')))
    return dest


if __name__=='__main__':
    os.umask(0o077)
    print(build(Path(sys.argv[1])))
