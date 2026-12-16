"""Letter weights, accumulation and tax scenarios. All output goes under the supplied data root."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from statistics import mean, median

from scripts import exit_prices as market
from scripts.exits import close
from scripts.holdings import letter, EDITIONS, growth
from scripts.study import lines, write

MATCH = {'Phillips':'PSX','U.S. Bancorp':'USB','The Goldman':'GS','Delta':'DAL',
         'Southwest':'LUV','Charter':'CHTR','United Continental':'UAL','Sanofi':'SNY',
         'USG':'USG','The Bank':'BNY','BYD':'BYDDY','General Motors':'GM','JPMorgan':'JPM',
         'Visa':'V','Chevron':'CVX','AbbVie':'ABBV','Merck':'MRK','ITOCHU':'ITOCY',
         'Mitsubishi':'MSBHF','Mitsui':'MITSY'}
OLD = ['c0bad8a76f','74780bb6ba','989ccdd048','c13b0a4632','477396b4ba']
EPS = {'IBM':[11.52,13.06,14.37,14.94,11.90,13.42], 'AAPL':[9.22,8.31,9.21]}
LEGACY = {'KO':'The Coca-Cola','AXP':'American Express','MCO':'Moody'}
FOREIGN = {'SNY','BYDDY','MSBHF','ITOCY','MITSY'}


def ticker(name):
    return next((v for k,v in MATCH.items() if name.upper().startswith(k.upper())),name)


def history(repo):
    for year,suffix in enumerate(OLD+EDITIONS,2011):
        edition = f'L-{year}-{suffix}-1'
        raw = lines(repo,edition)
        total, = [float(s.split('|')[-2].replace(',','').replace('$','')) for s in raw
                  if s.startswith(('| | Total Common Stocks','| | Total Equity Investments'))]
        for n,s in enumerate(raw,1):
            if not re.match(r'^\| [0-9,]+ \|',s) or s.count('|')!=6:
                continue
            shares,name,_,cost,value = [v.strip() for v in s.strip('|').split('|')]
            keys = dict(LEGACY,IBM='International Business Machines',AAPL='Apple')
            key = next((k for k,v in keys.items() if name.startswith(v)),None)
            if key:
                qty,c,m = [int(v.replace(',','').strip('$ ')) for v in (shares,cost,value)]
                yield dict(year=year,ticker=key,shares=qty,cost_m=c,market_m=m,
                           table_m=total,weight_pct=100*m/total,edition=edition,line=n)


def accumulation(rows):
    for k,eps in EPS.items():
        cost = shares = 0
        for y,e in enumerate(eps,2011 if k=='IBM' else 2016):
            r, = [r for r in rows if r['year']==y and r['ticker']==k]
            price = (r['cost_m']-cost)*1e6/(r['shares']-shares)
            delta = r['cost_m']-cost
            # Each reported basis is rounded to USD millions.
            usable = delta>1
            yield dict(**r,change_m=delta,net_price=price if usable else '',prior_eps=e,
                       implied_pe=price/e if usable else '')
            cost,shares = r['cost_m'],r['shares']


def read_prices(root,keys,fetch):
    directory = root/'weights/prices'
    directory.mkdir(parents=True,exist_ok=True)
    if fetch:
        with ThreadPoolExecutor(3) as pool:
            missing = [k for k in sorted(keys) if not (root/'exits/prices'/(k+'.json')).exists()]
            list(pool.map(lambda k:market.download(directory,k),missing))
    prices,manifest = {},[]
    for k in sorted(keys):
        p = directory/(k+'.json')
        if not p.exists():
            p = root/'exits/prices'/p.name
        data = p.read_bytes()
        prices[k] = market.parse(data,k)
        manifest.append(dict(symbol=k,url=market.url(k),sha256=hashlib.sha256(data).hexdigest()))
    return prices,manifest


def factor(prices,k,y):
    if k=='USG':
        # Published position / shares, proxy awards footnote, merger proceeds.
        return {2017:38.56/(1253e6/43387980),2018:(1851e6/43387980+.50)/38.56,
                2019:43.50/(1851e6/43387980),2020:1.0}[y]
    s = prices[k]
    return s[close(s,date(y,12,31))]/s[close(s,date(y-1,12,31))]


def arrivals(tables):
    seen = set()
    for y,rows in tables.items():
        for rank,r in enumerate(rows,1):
            k = r['ticker']
            if k not in seen and y>min(tables):
                later = [year for year,annual in tables.items() if year>=y and
                         any(item['ticker']==k for item in annual[:5])]
                yield dict(year=y,ticker=k,rank=rank,cost_m=r['cost_m'],
                           first_top5=min(later) if later else '')
            seen.add(k)


def portfolios(tables,prices):
    for lag in [0,1]:
        for mode in ['all','top5','top10','domestic','no_apple']:
            equal = weighted = spy = 100
            for year,rows in tables.items():
                y = year+1+lag
                selected = [r for r in rows if not (mode=='domestic' and r['ticker'] in FOREIGN)
                            and not (mode=='no_apple' and r['ticker']=='AAPL')]
                if mode.startswith('top'):
                    selected = selected[:int(mode[3:])]
                total = sum(r['market_m'] for r in selected)
                changes = [factor(prices,r['ticker'],y) for r in selected]
                eq = mean(changes)
                wt = sum(r['market_m']*g for r,g in zip(selected,changes))/total
                index = factor(prices,'SPY',y)
                weighted *= wt
                equal *= eq
                spy *= index
                yield dict(mode=mode,lag=lag,year=y,count=len(selected),weighted=weighted,equal=equal,
                           spy=spy,weighted_pct=100*(wt-1),equal_pct=100*(eq-1),spy_pct=100*(index-1))


def rounding_audit(tables, prices):
    """Reprice the same five holdings with and without annual percentage rounding."""
    exact = rounded = spy = spy_rounded = 100.0
    for year, rows in sorted(tables.items()):
        y = year + 2
        group = rows[:5]
        total = sum(r['market_m'] for r in group)
        factors = {k: factor(prices, k, y) for k in ['SPY', *(r['ticker'] for r in group)]}
        rounded_factors = {k: 1 + round((v - 1) * 100, 2) / 100 for k, v in factors.items()}
        differences = [k for k, v in rounded_factors.items() if abs(v - growth(k, y-1, y)) > 1e-10]
        exact *= sum(r['market_m'] * factors[r['ticker']] for r in group) / total
        rounded *= sum(r['market_m'] * rounded_factors[r['ticker']] for r in group) / total
        spy *= factors['SPY']
        spy_rounded *= rounded_factors['SPY']
        yield dict(year=y, top5=exact, top5_rounded=rounded, spy=spy,
                   spy_rounded=spy_rounded, unmatched_symbols=' '.join(differences))


def distributions(root,key,fetch):
    p = root/'weights/distributions'/(key+'.json')
    u = market.url(key).replace('1072915200','1356998400')+'&events=div%2Csplits'
    if fetch and not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        data = subprocess.check_output(['curl','--max-time','30','--retry','2','-fsSL',
                                              '-A','Mozilla/5.0',u])
        market.parse(data,key)
        with p.open('xb') as f:
            f.write(data)
    data = p.read_bytes()
    obj = json.loads(data)['chart']['result'][0]
    events = obj['events']
    if obj['meta']['symbol']!=key or events.get('splits'):
        raise ValueError(key)
    def day(t):
        return datetime.fromtimestamp(t,timezone.utc).date()
    prices = {day(t):v for t,v in zip(obj['timestamp'],obj['indicators']['quote'][0]['close'],strict=True) if v}
    div = sorted((day(d['date']),d['amount']) for d in events['dividends'].values())
    if len(div)!=52:
        raise ValueError((key,len(div)))
    return (prices,div),dict(symbol=key,url=u,sha256=hashlib.sha256(data).hexdigest())


def liquidate(series,year,end,capital,basis,rate):
    prices,div = series
    shares = capital/prices[close(prices,date(year,12,31))]
    for d,amount in div:
        if year<d.year<=end:
            net = shares*amount*(1-rate)
            shares += net/prices[d]
            basis += net
    value = shares*prices[close(prices,date(end,12,31))]
    return value-rate*max(0,value-basis)


def tax_cases(rows,data):
    for k in LEGACY:
        for y in range(2013,2025):
            r, = [r for r in rows if r['ticker']==k and r['year']==min(y,2021)]
            p = data[k][0]
            basis = 100*r['cost_m']*1e6/(r['shares']*p[close(p,date(y,12,31))])
            for rate in [0,.21,.35]:
                cash = 100-rate*max(0,100-basis)
                for end in sorted({min(y+5,2025),2025}):
                    hold = liquidate(data[k],y,end,100,basis,rate)
                    switch = liquidate(data['SPY'],y,end,cash,cash,rate)
                    yield dict(symbol=k,start=y,end=end,rate=rate,basis=basis,cash=cash,
                               hold=hold,switch=switch,gap=hold-switch)


def build(repo,root,fetch):
    out = root/'weights'
    tables = {y:[dict(**r,ticker=ticker(r['name'])) for r in letter(repo,y)] for y in range(2016,2022)}
    names = [r for rows in tables.values() for r in rows]
    keys = {r['ticker'] for r in names}|{'SPY'}
    prices,manifest = read_prices(root,keys-{'USG'},fetch)
    for r in names:
        for lag in [0,1]:
            r[f'factor_lag{lag}'] = factor(prices,r['ticker'],r['year']+1+lag)
    data = {}
    for key in [*LEGACY,'SPY']:
        data[key],record = distributions(root,key,fetch)
        manifest.append(record)
    rows = list(history(repo))
    newcomers = list(arrivals(tables))
    print('Median cost at first appearance after base year (USD m)',median(r['cost_m'] for r in newcomers))
    for name,records in [('sources',manifest),('universe',names),('positions',rows),('arrivals',newcomers),
                         ('rounding',rounding_audit(tables,prices)),
                         ('accumulation',accumulation(rows)),('portfolios',portfolios(tables,prices)),
                         ('tax',tax_cases(rows,data))]:
        write(out,name+'.csv',list(records))


if __name__=='__main__':
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument('repo',type=Path)
    parser.add_argument('root',type=Path)
    parser.add_argument('--fetch',action='store_true')
    args = parser.parse_args()
    build(args.repo,args.root,args.fetch)
