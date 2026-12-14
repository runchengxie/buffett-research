"""Compare mark-to-cost snapshots and post-sale total returns, without mixing the two."""
import argparse
from calendar import monthrange
from datetime import date, timedelta
from decimal import Decimal
import hashlib
import os
from pathlib import Path
from statistics import mean
import re

from scripts.exit_prices import SYMBOLS, parse, url
from scripts.study import lines, write

# Year, pinned edition, unit in millions, selected rows by match
TABLES = {
    1994: ('c3b6a0e8bf', '0.001', ['Washington Post','GEICO','Coca-Cola','American Express']),
    1995: ('43c9ce1c7e', '1', ['GEICO','Coca-Cola','American Express']),
    2016: ('3e2168bf02', '1', ['Apple','Coca-Cola','American Express','International Business Machines']),
    2019: ('0f26b0e920', '1', ['Apple','Coca-Cola','American Express','Delta Air','Southwest Airlines','United Continental']),
    2021: ('1cd1ff17f4', '1', ['Apple','Coca-Cola','American Express']),
}
EVENTS = [
    ('PSX','2014-02-25','exchange'),('GHC','2014-06-30','exchange'),
    ('XOM','2014-12-31','exit'),('COP','2014-12-31','exit'),
    ('WMT','2015-09-30','trim'),('GS','2015-09-30','trim'),
    ('PG','2016-02-29','exchange'),('IBM','2017-12-31','trim'),
    ('IBM','2018-03-31','exit'),('WMT','2018-09-30','exit'),
    *((k,'2020-04-30','exit') for k in ['DAL','AAL','UAL','LUV']),
    ('AAPL','2020-12-31','trim'),('AAPL','2024-09-30','trim'),
]


def snapshots(repo):
    for year,(suffix,scale,keys) in TABLES.items():
        edition = f'L-{year}-{suffix}-1'
        rows = []
        for n,raw in enumerate(lines(repo,edition),1):
            if not re.match(r'^\| (?:[0-9]+,[0-9,]+\s*\||\| (?:\| )?Total (?:Common Stocks|Equity Investments))',raw):
                continue
            fields = [s.strip() for s in raw.strip('|').split('|')]
            if raw.count('|')!=6:
                continue
            cost,value = [Decimal(s.replace(',','').replace('$','').strip())*Decimal(scale) for s in fields[-2:]]
            name = next((k for k in keys if k in raw),fields[-3] if year<2000 else fields[1])
            rows.append(dict(year=year,edition=edition,line=n,name=name,cost_m=cost,
                             market_m=value,gain_m=value-cost))
        if year==1994:
            if len(rows)!=10:
                raise ValueError(edition)
            total = sum(r['gain_m'] for r in rows)
        else:
            if 'Total ' not in rows[-1]['name']:
                raise ValueError(edition)
            total = rows[-1]['gain_m']
        if any(sum(r['name']==k for r in rows)!=1 for k in keys):
            raise ValueError(edition)
        for r in rows:
            if r['name'] in keys:
                yield dict(**r,denominator_m=total,share_pct=100*r['gain_m']/total)


def close(series, target):
    for lag in range(7):
        day = target-timedelta(days=lag)
        if day in series:
            return day
    raise ValueError(target)


def compare(prices, key, start, horizon):
    y = start.year+horizon
    target = date(y,start.month,min(start.day,monthrange(y,start.month)[1]))
    if target>date(2025,12,31):
        return None
    a,b = [close(prices['SPY'],d) for d in (start,target)]
    def wealth(s):
        return 100*prices[s][b]/prices[s][a]
    return dict(start=a,end=b,stock=wealth(key),spy=wealth('SPY'),brk=wealth('BRK-B'),
                gap=wealth(key)-wealth('SPY'))


def sensitivity(prices,key,start,years,kind):
    # Move both endpoints together. This checks date sensitivity, not execution probability.
    if kind=='exchange':
        return {}
    first = date(start.year,1 if key=='AAPL' else (4 if start.month==4 else start.month-2),1)
    gaps = [compare(prices,key,d,years)['gap'] for d in prices['SPY'] if first<=d<=start]
    return dict(window_start=first,n=len(gaps),low_gap=min(gaps),high_gap=max(gaps))


def summary(rows,results,entries):
    def total(year,names):
        selected = [r for r in rows if r['year']==year and r['name'] in names]
        if len(selected)!=len(names):
            raise ValueError(names)
        return sum(r['gain_m'] for r in selected), selected[0]['denominator_m']
    trio = ['Apple','American Express','Coca-Cola']
    early,base = total(2016,trio)
    late,end = total(2021,trio)
    change = end-base
    apple = total(2021,['Apple'])[0]-total(2016,['Apple'])[0]
    airlines = ['AAL','DAL','LUV','UAL']
    five = [r for r in results if r['years']==5 and 'gap' in r]
    ten = [r for r in results if r['years']==10 and 'gap' in r]
    purchased = {r['symbol']:r['stock'] for r in entries}
    spy = next(r['spy'] for r in entries if r['symbol']=='AAPL')
    air = mean(purchased[k] for k in airlines)
    return dict(apple_change_m=apple,table_change_m=change,apple_pct=100*apple/change,
                trio_pct=100*(late-early)/change,air_2016=air,
                apple_and_air_2016=(purchased['AAPL']+4*air)/5,
                apple_break_even_pct=100*(spy-air)/(purchased['AAPL']-air),
                air_2020=mean(r['stock'] for r in five if r['symbol'] in airlines),
                five_below=sum(r['gap']<0 for r in five),five_total=len(five),
                ten_below=sum(r['gap']<0 for r in ten),ten_total=len(ten))


def build(repo,folder):
    prices,manifest = {},[]
    for s in SYMBOLS:
        data = (folder/'prices'/(s+'.json')).read_bytes()
        prices[s] = parse(data,s)
        manifest.append(dict(symbol=s,url=url(s),sha256=hashlib.sha256(data).hexdigest()))
    write(folder,'sources.csv',manifest)
    rows = list(snapshots(repo))
    write(folder,'snapshots.csv',rows)
    results = []
    for key,stamp,kind in EVENTS:
        start = date.fromisoformat(stamp)
        for years in (5,10):
            row = dict(symbol=key,anchor=stamp,kind=kind,years=years)
            result = compare(prices,key,start,years)
            if result:
                row.update(result)
                late = compare(prices,key,date(start.year,12,31),years)
                row['year_end_gap'] = late['gap']
                row.update(sensitivity(prices,key,start,years,kind))
            results.append(row)
    for row in results:
        for key in ('window_start','n','low_gap','high_gap'):
            row.setdefault(key,'')
    write(folder,'exits.csv',results)
    entries = []
    for key in ['IBM','AAPL','AAL','DAL','LUV','UAL']:
        start = date(2011 if key=='IBM' else 2016,12,31)
        entries.append(dict(symbol=key,**compare(prices,key,start,5)))
    write(folder,'entries.csv',entries)
    write(folder,'summary.csv',[summary(rows,results,entries)])


if __name__=='__main__':
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument('repo',type=Path)
    parser.add_argument('folder',type=Path)
    args = parser.parse_args()
    build(args.repo,args.folder)
