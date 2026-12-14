"""Historical experiments, nominal USD total returns. Sources in docs/holdings.md."""
import argparse
from math import prod
import os
from pathlib import Path
import re

from scripts.study import lines, write

EDITIONS = ['3e2168bf02','9478c6f2ef','2951651acf','0f26b0e920','961e862164','1cd1ff17f4']
NAMES = {'Apple':'AAPL','American Express':'AXP','The Coca-Cola':'KO','Wells Fargo':'WFC',
         'Bank of America':'BAC','International Business':'IBM','Verizon':'VZ','Moody':'MCO'}
# Calendar percentages ending 2024, only years needed for the selected cohorts.
RETURNS = {
    'AAPL':[48.46,-5.39,88.96,82.31,34.65,-26.40,49.01,30.71],
    'AXP':[36.22,-2.62,32.52,-1.14,36.88,-8.52,28.67,60.32],
    'KO':[14.38,6.77,20.60,2.47,11.37,10.61,-4.43,8.88],
    'SPY':[21.71,-4.57,31.22,18.33,28.73,-18.18,26.18,24.89],
    'BRK-B':[21.62,3.01,10.93,2.37,28.95,3.31,15.46,27.09],
    'IBM':[-22.56,23.58,-1.16,16.65,10.64,21.85,39.27],
    'WFC':[-21.83,21.44,-41.65,61.15,-11.92,22.94,46.48],
    'BAC':[46.19,-11.63,49.61,-23.82,4.83,33.85],
    'VZ':[-20.02,2.71,13.14],
    'MCO':[41.52,22.17],
}


def letter(repo, year):
    edition = f'L-{year}-{EDITIONS[year-2016]}-1'
    rows = []
    for n,raw in enumerate(lines(repo,edition),1):
        if raw.count("|") != 6 or not re.match(r'^\| [0-9,]+ \|',raw):
            continue
        shares,name,_,cost,value = [x.strip() for x in raw.strip('|').split('|')]
        qty,basis,market = (int(x.replace(',','').strip('$ ')) for x in (shares,cost,value))
        key = next((v for k,v in NAMES.items() if name.startswith(k)),name)
        rows.append(dict(year=year,name=key,shares=qty,cost_m=basis,market_m=market,
                         edition=edition,line=n))
    if len(rows) != 15:
        raise ValueError(edition,[r["name"] for r in rows])
    return sorted(rows,key=lambda x:-x['market_m'])


def growth(key,start,end):
    series = RETURNS[key]
    if not 2024-len(series) <= start < end <= 2024:
        raise ValueError((key,start,end))
    return prod(1+series[y-2025]/100 for y in range(start+1,end+1))


def experiment(rows,start,end,label):
    total = sum(r['market_m'] for r in rows)
    weights = {r['name']:r['market_m']/total for r in rows}
    spy = 100*growth('SPY',start,end)
    gains = {k:100*w*(growth(k,start,end)-1) for k,w in weights.items()}
    final = 100+sum(gains.values())
    out = dict(sample=label,letter=rows[0]['year'],start=start,end=end,
               wealth=final,spy=spy,brk_b=100*growth('BRK-B',start,end),
               equal=100*sum(growth(k,start,end) for k in weights)/len(weights))
    detail = [dict(**out,ticker=k,weight_pct=100*w,gain=gains[k],
                   cash_replacement=final-gains[k],spy_replacement=final-gains[k]+w*(spy-100),
                   redistributed=100+(final-100-gains[k])/(1-w)) for k,w in weights.items()]
    return out,detail


def apple(tables):
    previous = basis = 0
    for year,eps in enumerate([8.31,9.21,11.91,2.97,3.28,5.61],2016):
        row = next(r for r in tables[year] if r['name']=='AAPL')
        shares = row['shares']*(4 if year<2020 else 1)
        delta = shares-previous
        price = row['market_m']*1e6/shares
        unit = (row['cost_m']-basis)*1e6/delta if delta>0 else ''
        yield dict(period=str(year),source='letter',adjusted_shares=shares,net=delta,
                   quote=price,eps=eps/4 if year<2019 else eps,
                   pe=price/(eps/4 if year<2019 else eps),net_cost_per_share=unit)
        previous,basis = shares,row['cost_m']
    previous = None
    for period,shares,price in [('2023Q4',905560000,192.53),('2024Q1',789368450,171.48),
                                ('2024Q2',400000000,210.62),('2024Q3',300000000,233),
                                ('2024Q4',300000000,250.42)]:
        eps = 6.08 if period=='2024Q4' else 6.13
        yield dict(period=period,source='13F',adjusted_shares=shares,
                   net=shares-previous if previous else '',quote=price,eps=eps,
                   pe=price/eps,net_cost_per_share='')
        previous=shares


def rotate(tables, tax=0):
    # Fully sell each year. Losses carry forward, no refunds. Stylized tax on total gain.
    balance = benchmark = 100
    substitute = capped = 100
    loss = 0
    for year,table in tables.items():
        group = table[:5]
        start = year+1
        end = start+1
        one,parts = experiment(group,start,end,'annual')
        apple_row = next(p for p in parts if p['ticker']=='AAPL')
        substitute *= apple_row['spy_replacement']/100
        overflow = max(0,apple_row['weight_pct']-20)
        capped *= (one['wealth']+overflow*(growth('SPY',start,end)-growth('AAPL',start,end)))/100
        profit = balance*(one['wealth']/100-1)
        taxable = max(0,profit-loss)
        loss = max(0,loss-profit)
        balance += profit-tax*taxable
        benchmark *= one['spy']/100
        yield dict(year=end,tax=tax,wealth=balance,spy_pretax=benchmark,
                   replace_pretax=substitute,cap20_pretax=capped,
                   brk_pretax=100*growth('BRK-B',2017,end),
                   deferred20=balance-.2*max(0,balance-100) if tax==0 else '',
                   annual_pct=one['wealth']-100,spy_pct=one['spy']-100,
                   replace_apple_pct=apple_row['spy_replacement']-100,apple_pct=apple_row['weight_pct'])


def build(repo,out):
    out.mkdir(parents=True,exist_ok=True)
    tables = {y:letter(repo,y) for y in range(2016,2022)}
    write(out,'letters.csv',[r for rows in tables.values() for r in rows])
    write(out,'apple.csv',list(apple(tables)))
    write(out,'annual.csv',[r for tax in [0,.2] for r in rotate(tables,tax)])
    summaries,detail = [],[]
    for y,rows in tables.items():
        trio = [r for r in rows if r['name'] in ('KO','AXP','AAPL')]
        for sample,start,group in [('retrospective',y,trio),('top5',y+1,rows[:5])]:
            for end in sorted({start+2,2024}):
                result,parts = experiment(group,start,end,sample)
                summaries.append(result)
                detail.extend(parts)
    write(out,'samples.csv',summaries)
    write(out,'contributions.csv',detail)


if __name__=='__main__':
    os.umask(0o077)
    parser=argparse.ArgumentParser()
    parser.add_argument('repo',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    build(args.repo,args.out)
