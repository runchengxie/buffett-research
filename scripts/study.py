"""Extract selected tables from pinned editions. Amounts in USD thousands except float (millions)."""
import argparse
import csv
from decimal import Decimal as D
from pathlib import Path
import os
import re
import json
from functools import lru_cache

TABLES = {
    1988: ('L-1988-19e0d53f35-1',232,'ABC KO FRE GEICO WPO'),
    1989: ('L-1989-73370bd2ed-1',872,'ABC KO FRE GEICO WPO'),
    1990: ('L-1990-2572b44df1-1',295,'ABC KO FRE GEICO WPO WFC'),
    1991: ('L-1991-568e1eee9f-1',291,'ABC KO FRE GEICO GIL GUIN WPO WFC'),
}
LABELS = dict(ABC='Capital Cities', KO='Coca-Cola', FRE='Federal Home Loan',
              GEICO='GEICO', WPO='Washington Post', WFC='Wells Fargo',
              GIL='Gillette', GUIN='Guinness')


@lru_cache(maxsize=2)
def financial_rows(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def lines(repo, name):
    """Restore table layout at stable row identifiers."""
    rows = financial_rows(repo)[name]
    result = [''] * max(map(int, rows))
    for n, fields in rows.items():
        result[int(n)-1] = re.sub(r' +[|]', ' |', ' | '.join(fields).strip())
    return result


def positions(repo):
    for year,(name,start,names) in TABLES.items():
        source = lines(repo,name)
        batch = []
        for n,key in enumerate(names.split(), start):
            raw = source[n-1]
            if LABELS[key] not in raw:
                raise ValueError((name,n))
            shares,cost,value = map(int,re.findall(r'\d+', raw.replace(',','')))
            batch.append(dict(year=year, company=key, shares=shares, cost_k=cost,
                              market_k=value, edition=name, line=n))
        total = sum(r['market_k'] for r in batch)
        for r in batch:
            r['subset_weight_pct'] = round(D(100)*r['market_k']/total,3)
            yield r


def bridge(rows, year):
    old = {r['company']:r for r in rows if r['year']==year-1}
    for r in rows:
        if r['year']!=year or r['company'] not in old:
            continue
        key = r['company']
        prior = old[key]
        factor = 2 if (year,key)==(1990,'KO') else 1
        cost = r['cost_k']-prior['cost_k']
        delta = r['shares']-factor*prior['shares']
        change = r['market_k']-prior['market_k']
        yield dict(year=year,company=key,split=factor,net_shares=delta,
                   cost_change_k=cost,value_change_k=change,
                   unrealized_change_k=change-cost,
                   implied_price=round(D(cost)*1000/delta,4) if delta>0 and cost>0 else '')


def float_table(repo, rate):
    base = lines(repo,'L-2002-9eaa33e2a1-1')[145]
    opening = int(base.strip(' |').split('|')[-1].replace(',',''))
    for year,raw in enumerate(lines(repo,'L-2007-53e46f2956-1')[377:382],2003):
        y,profit,end = map(int,re.findall(r'\d+',raw.replace(',','')))
        if year!=y or '(' in raw:
            raise ValueError(raw)
        avg = D(opening+end)/2
        yield dict(year=year,opening_m=opening,closing_m=end,avg_m=avg,
                   underwriting_m=profit,proxy_cost_pct=round(-100*profit/avg,3),
                   yield_assumption=rate,illustrative_income_m=avg*rate)
        opening=end


def write(folder, name, rows):
    with (folder/name).open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def build(repo, out, rate):
    out.mkdir(parents=True,exist_ok=True)
    rows = list(positions(repo))
    write(out,'positions.csv',rows)
    moves = [x for year in (1989,1990,1991) for x in bridge(rows,year)]
    write(out,'bridge.csv',moves)
    fl = list(float_table(repo,rate))
    write(out,'float.csv',fl)
    for year in TABLES:
        subset = [r for r in rows if r['year']==year]
        change = [r for r in moves if r['year']==year]
        print(year, 'market_k',sum(r['market_k'] for r in subset),
              'KO weight',next(r['subset_weight_pct'] for r in subset if r['company']=='KO'),
              'common-name unrealized change_k',sum(r['unrealized_change_k'] for r in change))
    print('Float totals (USD m)',{field:sum(r[field] for r in fl)
        for field in ['avg_m','underwriting_m','illustrative_income_m']})


if __name__=='__main__':
    os.umask(0o077)
    parser=argparse.ArgumentParser()
    parser.add_argument('repo', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--rate',type=D,default=D('0.04'))
    a=parser.parse_args()
    build(a.repo,a.out,a.rate)
