import unittest
from datetime import date
from decimal import Decimal
from scripts import exits
from tests.test_study import CODE


class Exits(unittest.TestCase):
    def test_denominators(self):
        rows = list(exits.snapshots(CODE/'buffett-archive'))
        self.assertEqual(len(rows),20)
        self.assertEqual(rows[0]['denominator_m'],Decimal('9417.611'))
        self.assertEqual(rows[-1]['denominator_m'],246114)
        self.assertEqual(sum(r['gain_m'] for r in rows if r['year']==2021),175968)
        self.assertEqual(next(r['gain_m'] for r in rows if r['name'].startswith('International')),-331)

    def test_calendar(self):
        a,b = date(2016,2,29),date(2021,2,26)
        data = {'SPY':{a:10,b:15},'BRK-B':{a:1,b:2},'PG':{a:20,b:25}}
        result = exits.compare(data,'PG',a,5)
        self.assertEqual(result['end'],b)
        self.assertEqual(result['gap'],-25)
        self.assertIsNone(exits.compare(data,'PG',a,10))
        del data['PG'][b]
        with self.assertRaises(KeyError):
            exits.compare(data,'PG',a,5)

    def test_unavailable(self):
        self.assertIsNone(exits.compare({},'AAPL',date(2024,9,30),5))
        with self.assertRaises(ValueError):
            exits.close({date(2018,3,1):42},date(2018,3,31))
