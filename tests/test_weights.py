from datetime import date
import unittest
from scripts import weights as w
from tests.test_study import FACTS


class Weights(unittest.TestCase):
    def test_basis_and_split(self):
        rows = list(w.history(FACTS))
        additions = list(w.accumulation(rows))
        self.assertEqual([r['change_m'] for r in additions[-3:]],[6747,14214,15083])
        self.assertAlmostEqual(additions[-1]['implied_pe'],18.49,places=2)
        self.assertEqual(additions[2]['net_price'],'')
        for key in w.LEGACY:
            series = [r for r in rows if r['ticker']==key and r['year']>=2013]
            self.assertEqual(len(series),9)
            self.assertEqual(len({(r['shares'],r['cost_m']) for r in series}),1)

    def test_arrivals(self):
        tables = {y:[dict(**r,ticker=w.ticker(r['name'])) for r in w.letter(FACTS,y)]
                  for y in range(2016,2022)}
        rows = list(w.arrivals(tables))
        self.assertEqual(len(rows),13)
        self.assertEqual([r['ticker'] for r in rows if r['first_top5']],['BAC','VZ'])
        self.assertEqual(w.median(r['cost_m'] for r in rows),2230)

    def test_dividend_cost(self):
        series = ({date(2019,12,31):100,date(2020,6,1):100,date(2020,12,31):120},
                  [(date(2020,6,1),10)])
        # Net dividend 8 buys .08 shares, adjusts basis from 10 to 18.
        self.assertAlmostEqual(w.liquidate(series,2019,2020,100,10,.2),129.6-.2*(129.6-18))
        self.assertAlmostEqual(w.liquidate(series,2019,2020,100,10,0),132)

    def test_cash_merger(self):
        self.assertEqual(w.factor({},'USG',2020),1)
        self.assertAlmostEqual(w.factor({},'USG',2019)*1851e6/43387980,43.50)

    def test_same_stocks(self):
        data = {k:{date(2019,12,31):1,date(2020,12,31):v,date(2021,12,31):v}
                for k,v in [('SPY',1.2),('AAPL',2),('KO',1)]}
        rows = [dict(ticker='AAPL',market_m=3),dict(ticker='KO',market_m=1)]
        p = list(w.portfolios({2019:rows},data))
        self.assertEqual((p[0]['weighted'],p[0]['equal'],p[0]['spy']),(175,150,120))
        self.assertEqual(p[5]['weighted'],100)

    def test_round_before_weighting(self):
        # Use one known holding to isolate the annual precision change.
        prices = {k: {date(2017,12,31): 100, date(2018,12,31): v}
                  for k, v in [('SPY',95.4302), ('AAPL',94.612)]}
        table = {2016: [dict(ticker='AAPL', market_m=10)]}
        row, = w.rounding_audit(table, prices)
        self.assertAlmostEqual(row['top5'], 94.612)
        self.assertAlmostEqual(row['top5_rounded'], 94.61)
        self.assertAlmostEqual(row['spy_rounded'], 95.43)
        self.assertEqual(row['unmatched_symbols'], '')
        prices['AAPL'][date(2018,12,31)] = 94.62
        row, = w.rounding_audit(table, prices)
        self.assertEqual(row['unmatched_symbols'], 'AAPL')
