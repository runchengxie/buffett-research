import unittest

from scripts import holdings as h
from tests.test_study import CODE


class Holdings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables = {y:h.letter(CODE/'buffett-archive',y) for y in range(2016,2022)}

    def test_snapshot(self):
        rows = self.tables[2017][:5]
        self.assertEqual([r['name'] for r in rows],['WFC','AAPL','BAC','KO','AXP'])
        self.assertEqual(sum(r['market_m'] for r in rows),111561)
        with self.assertRaises(ValueError):
            h.growth('MCO',2021,2024)

    def test_contribution(self):
        trio = [r for r in self.tables[2016] if r['name'] in ('AAPL','AXP','KO')]
        s,d = h.experiment(trio,2016,2024,'retrospective')
        self.assertAlmostEqual(sum(p['gain'] for p in d),s['wealth']-100)
        self.assertEqual(round(s['wealth'],2),426.10)
        self.assertEqual(round(d[-1]['spy_replacement'],2),297.15)
        self.assertAlmostEqual(d[-1]['redistributed'],h.experiment(trio[:-1],2016,2024,'two')[0]['wealth'])

    def test_split_and_boundary(self):
        a = list(h.apple(self.tables))
        self.assertEqual(a[4]['net'],907559761-250866566*4)
        self.assertEqual(a[5]['net'],0)
        self.assertEqual(a[6]['net'],'')
        self.assertEqual(sum(r['net'] for r in a[7:]),-605560000)
        self.assertEqual(round(a[7]['pe'],2),27.97)

    def test_lag_tax_and_cap(self):
        r = list(h.rotate(self.tables))
        taxed = list(h.rotate(self.tables,.2))
        self.assertEqual(r[0]['year'],2018)
        self.assertEqual(r[0]['wealth'],r[0]['cap20_pretax'])
        self.assertAlmostEqual(taxed[1]['wealth'],100+.8*(r[1]['wealth']-100))
        self.assertEqual(round(taxed[-1]['wealth'],2),194.63)
        self.assertEqual([round(r[-1][k],2) for k in ('wealth','spy_pretax','cap20_pretax','replace_pretax')],
                         [225.59,196.93,195.35,154.49])
