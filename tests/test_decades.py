from datetime import date
import unittest
from scripts import decades as d
from tests.test_study import CODE


class Decades(unittest.TestCase):
    def test_pairs(self):
        paired = list(d.pairs(CODE/'buffett-archive'))
        self.assertEqual(len(paired),139)
        self.assertEqual(len({(r['year'],r['key']) for r in paired}),139)
        self.assertEqual([r['year'] for r in d.years(paired) if not r['weighted']],[1983])
        self.assertFalse(any(r['year']==1990 and r['key']=='cocacolaco' for r in paired))
        rows = list(d.decades(paired))
        self.assertEqual([r['wins'] for r in rows],[2,4,4,1])
        self.assertEqual([r['largest'] for r in rows],['safecocorp','geico','cocacolaco','posco'])

    def test_after(self):
        a,b,c = date(1998,12,31),date(1999,6,1),date(1999,12,31)
        series = ({a:100,b:100,c:120},[(a,10),(b,10)])
        self.assertAlmostEqual(d.after(series,a,c,100,10,.2),129.6-.2*(129.6-18))

    def test_wells(self):
        self.assertEqual([round(r['pe'],2) for r in d.wells(CODE/'buffett-archive')],[11.8,11.49,10.52])
