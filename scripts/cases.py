"""Small independent checks on the numbers in the case notes. USD millions."""
from decimal import Decimal as D
from math import prod
import json

# Annual dividend-reinvested percentages from https://totalrealreturns.com/n/XOM,SPY
# and https://totalrealreturns.com/n/COP for 2015-2024. Read 2026-12-14.
RETURNS = {
    'XOM':[-12.79,19.88,-3.81,-15.09,7.23,-36.21,57.58,87.41,-6.26,11.26],
    'COP':[-29.01,10.13,11.95,15.63,6.63,-36.04,86.60,71.69,1.98,-12.17],
    'SPY':[1.23,12,21.71,-4.57,31.22,18.33,28.73,-18.18,26.18,24.89],
}


def growth(start, end):
    if not 2014 <= start < end <= 2024:
        raise ValueError('Only whole years after 2014 through 2024')
    return {k:round(100*prod(1+p/100 for p in series[start-2014:end-2014]),2)
            for k,series in RETURNS.items()}


def cases():
    # Sources and source limitations in docs/studies.md.
    return {
        'wealth_100':{f'{a}-{b}':growth(a,b) for a,b in [(2014,2019),(2019,2024),(2014,2024)]},
        'sees_net_full_equity_estimate':round(34.661/0.99-10,3),
        'petrochina_before_dividends':dict(proceeds_over_cost=round(4000/488,2),
                                          gain_after_reported_tax=4000-488-1200),
        'walmart_extra_cost_upper_bound':{str(step):100*step for step in (.25, .50, 1)},
        'pcc_offer_pe':round(235/10.66,2),
        'pcc_signing_pe':round(235/(10.66-3.31+2.87),2),
        'wells_loss_m':{str(p):int(D(48000)*D(str(p))*D('0.30')) for p in (.05,.10,.15)}
    }


if __name__=='__main__':
    print(json.dumps(cases(),indent=2))
