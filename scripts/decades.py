"""Retrospective common-share samples and hypothetical switches out of Coca-Cola."""
import argparse
from datetime import date, datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
from statistics import mean
import subprocess

from scripts import exit_prices, study
from scripts.exits import close

EDITIONS = """e10706e5a2 3fbfc3d02a 69fa9b003d 29bfb75ca8 9a69cc58e1 c1dbdfabdb fc85940ea2
cdfad5fb9a 5fb1902a6c 44ef365d84 8e4dca710f 19e0d53f35 e3ce9d6ea1 2572b44df1
568e1eee9f 03da26e5d4 1fb9ee35ee c3b6a0e8bf 43c9ce1c7e f7c6ab9040 128b6b9006
d7f1b591dd 86cf1af6ad 2c334b30c1 cd519ef90d 9eaa33e2a1 fa9bea3748 1ca33d9cca
52a402b41f f08defea46 5a43372aaf 15cd77d53a b37904e409""".split()


def name_of(s):
    s = re.sub(r'^\([abc]\)\s*|^The ', '', s).removeprefix('The ')
    s = re.sub('[^a-z]','',s.lower())
    if s.startswith(('governmentemployees','geico')):
        return 'geico'
    for alias in ('mtbank','tesco','kaiseralum','capitalcities','ogilvy','mediageneral'):
        if s.startswith(alias):
            return alias
    if s.startswith('federalhomeloan'):
        return 'freddiemac'
    return s[:10]


def snapshot(repo,y,suffix):
    edition = f'L-{y}-{suffix}-1'
    holdings = {}
    for n,s in enumerate(study.lines(repo,edition),1):
        if not re.match(r'^\| [0-9]+,[0-9,]+\s*\|',s) or 'Convertible Preferred' in s:
            continue
        parts = [v.strip() for v in s.strip('|').split('|') if v.strip()]
        if len(parts)<4 or not re.search('[a-zA-Z]',parts[1]):
            continue
        shares,name = int(parts[0].replace(',','')),parts[1]
        value = float(parts[-1].replace('$','').replace(',','').strip())/(1000 if y<1995 else 1)
        k = name_of(name)
        if k in holdings:
            raise ValueError((y,k))
        holdings[k] = dict(edition=edition,line=n,company=name,shares=shares,value=value)
    return holdings


def pairs(repo):
    previous = {}
    for y,suffix in enumerate(EDITIONS,1977):
        now = snapshot(repo,y,suffix)
        for k,r in now.items():
            if k not in previous or previous[k]['shares']!=r['shares']:
                continue
            old = previous[k]
            yield dict(year=y,key=k,company=r['company'],shares=r['shares'],
                       start_m=old['value'],end_m=r['value'],old=old['edition'],old_line=old['line'],
                       new=r['edition'],new_line=r['line'])
        previous = now


def years(paired):
    for y in range(1978,2010):
        group = [r for r in paired if r['year']==y]
        row = dict(year=y,n=len(group),weighted=None,equal=None)
        if len(group)>=2:
            row.update(weighted=sum(r['end_m'] for r in group)/sum(r['start_m'] for r in group),
                       equal=mean(r['end_m']/r['start_m'] for r in group))
        yield row


def calendar(t):
    return datetime.fromtimestamp(t,timezone.utc).date()


def data(folder,k,fetch):
    url = exit_prices.url(k).replace('1072915200','883612800')+'&events=div%2Csplits'
    path = folder/(k+'.json')
    if fetch and not path.exists():
        raw = subprocess.check_output(['curl','--max-time','30','--retry','2','-fsSL','-A','Mozilla/5.0',url])
        exit_prices.parse(raw,k)
        with path.open('xb') as out:
            out.write(raw)
    raw = path.read_bytes()
    obj = json.loads(raw)['chart']['result'][0]
    if obj['meta']['symbol']!=k or obj['meta']['currency']!='USD':
        raise ValueError(k)
    # Quotes and distributions already use split-adjusted units.
    prices = {calendar(t):v for t,v in zip(obj['timestamp'],obj['indicators']['quote'][0]['close'],strict=True) if v}
    dividends = sorted((calendar(d['date']),d['amount']) for d in obj['events']['dividends'].values())
    if k=='KO':
        # Company reports $0.72 for 2001 before the 2012 2:1 split.
        dividends = [(d,v) for d,v in dividends if (d,v)!=(date(2001,9,12),.18)]
        if abs(sum(v for d,v in dividends if d.year==2001)-.36)>1e-8:
            raise ValueError('Check Coca-Cola 2001 dividends')
    return (prices,dividends),dict(symbol=k,url=url,sha256=hashlib.sha256(raw).hexdigest())


def after(series,start,end,capital,basis,tax):
    p,div = series
    shares = capital/p[start]
    for d,amount in div:
        if start<d<=end:
            net = shares*amount*(1-tax)
            day = d if d in p else min(t for t in p if t>d)
            if (day-d).days>7 or day>end:
                raise ValueError((d,day))
            shares += net/p[day]
            basis += net
    value = shares*p[end]
    return value-tax*max(0,value-basis)


def switches(series):
    ko = series['KO'][0]
    peak = max((d for d in ko if d.year==1998),key=ko.get)
    for start in [peak]+[close(ko,date(y,12,31)) for y in range(1998,2025)]:
        basis = 100*(1299/400)/ko[start]
        for horizon in sorted({start.year+5,start.year+10,2025}):
            if horizon>2025:
                continue
            target = date(horizon,12,31) if horizon==2025 or start!=peak else start.replace(year=horizon)
            end = close(ko,target)
            for tax in (0,.21,.35):
                keep = after(series['KO'],start,end,100,basis,tax)
                cash = 100-tax*max(0,100-basis)
                for k,v in series.items():
                    if k=='KO' or start<min(v[0]):
                        continue
                    alt = after(v,start,end,cash,cash,tax)
                    yield dict(start=start,end=end,tax=tax,price=ko[start],basis=basis,cash=cash,
                               alternative=k,hold=keep,switch=alt,advantage=alt-keep)


def decades(paired):
    annual = list(years(paired))
    for start in (1970,1980,1990,2000):
        group = [r for r in annual if start<=r['year']<start+10 and r['n']>=2]
        # Add each stock's annual excess contribution against equal weights, in points.
        by_key = {}
        for r in group:
            stocks = [s for s in paired if s['year']==r['year']]
            total = sum(s['start_m'] for s in stocks)
            for s in stocks:
                points = 100*(s['start_m']/total-1/r['n'])*(s['end_m']/s['start_m']-1)
                by_key[s['key']] = by_key.get(s['key'],0)+points
        lead = max(by_key,key=lambda k:abs(by_key[k]))
        yield dict(decade=start,n=len(group),wins=sum(r['weighted']>r['equal'] for r in group),
                   weighted_pct=100*mean(r['weighted']-1 for r in group),
                   equal_pct=100*mean(r['equal']-1 for r in group),
                   largest=lead,annual_points=by_key[lead]/len(group))


def wells(repo):
    previous = None
    for y,suffix,eps in [(2010,'9fae65c7fd',0),(2011,'c0bad8a76f',2.21),
                         (2012,'74780bb6ba',2.82),(2013,'989ccdd048',3.36)]:
        edition = f'L-{y}-{suffix}-1'
        raw, = [s for s in study.lines(repo,edition) if '| Wells Fargo & Company |' in s]
        cols = raw.strip('|').replace(',','').split('|')
        shares,cost = int(cols[0]),int(cols[-2])
        if previous:
            price = 1e6*(cost-previous[1])/(shares-previous[0])
            yield dict(year=y,edition=edition,net_price=price,prior_eps=eps,pe=price/eps)
        previous = shares,cost


def build(repo,root,fetch=False):
    out = root/'decades'
    folder = out/'prices'
    folder.mkdir(parents=True,exist_ok=True)
    series,manifest = {},[]
    for k in ['KO','PEP','MCD','SPY','XLP']:
        series[k],r = data(folder,k,fetch)
        manifest.append(r)
    paired = list(pairs(repo))
    for name,rows in [('wells',list(wells(repo))),('decades',list(decades(paired))),('manifest',manifest),('pairs',paired),('years',list(years(paired))),
                      ('switches',list(switches(series)))]:
        study.write(out,name+'.csv',rows)


if __name__=='__main__':
    os.umask(0o077)
    p = argparse.ArgumentParser()
    p.add_argument('repo',type=Path)
    p.add_argument('data',type=Path)
    p.add_argument('--fetch',action='store_true')
    args = p.parse_args()
    build(args.repo,args.data,args.fetch)
