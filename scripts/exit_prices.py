"""Cache daily public series locally. Reuse existing downloads without replacing them."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys

SYMBOLS = 'XOM COP PSX GHC WMT GS PG IBM AAL DAL LUV UAL AAPL SPY BRK-B'.split()


def url(symbol):
    start = int(datetime(2004,1,1,tzinfo=timezone.utc).timestamp())
    end = int(datetime(2026,1,1,tzinfo=timezone.utc).timestamp())
    return (f'https://query1.finance.yahoo.com/v8/finance/chart/{symbol}'
            f'?period1={start}&period2={end}&interval=1d')


def parse(data, symbol):
    obj = json.loads(data)['chart']['result'][0]
    meta = obj['meta']
    if meta['symbol'] != symbol or meta['currency'] != 'USD':
        raise ValueError(symbol)
    adj = obj['indicators']['adjclose'][0]['adjclose']
    return {datetime.fromtimestamp(t,timezone.utc).date():p
            for t,p in zip(obj['timestamp'],adj,strict=True) if p and p>0}


def download(folder,symbol):
    path = folder/(symbol+'.json')
    if not path.exists():
        data = subprocess.check_output(['curl','--max-time','30','--retry','2','-fsSL',
                                        '-A','Mozilla/5.0',url(symbol)])
        parse(data,symbol)
        with path.open('xb') as out:
            out.write(data)
    data = path.read_bytes()
    prices = parse(data,symbol)
    print(symbol,min(prices),max(prices),hashlib.sha256(data).hexdigest()[:10],flush=True)


if __name__=='__main__':
    import os
    os.umask(0o077)
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda s:download(folder,s),SYMBOLS))
