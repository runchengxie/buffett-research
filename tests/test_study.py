from datetime import date
from decimal import Decimal
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

from scripts import cases, lab, sources, study

ROOT = Path(__file__).resolve().parents[1]
CODE = Path(os.environ.get('CODE_ROOT',ROOT.parent))
if not (CODE/'buffett-archive').is_dir() and ROOT.parent.name=='.worktrees':
    CODE = ROOT.parents[1]


class Checks(unittest.TestCase):
    def test_manifest(self):
        records=json.loads(sources.MANIFEST.read_text())
        self.assertEqual(len(records),52)
        self.assertEqual(len({r['sha256'] for r in records}),52)
        self.assertEqual(len({r['url'].split('/')[-1] for r in records}),52)
        self.assertEqual(sum(r['pages'] for r in records),2285)
        self.assertEqual(sum(r['pages'] for r in records if r['scan']),86)
        for r in records:
            self.assertRegex(r['url'], r'^https://(theoraclesclassroom.com|www.berkshirehathaway.com)/')

    def test_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            entry=json.loads(sources.MANIFEST.read_text())[0]
            path=Path(tmp)/'originals'/entry['url'].split('/')[-1]
            path.parent.mkdir()
            path.write_bytes(b'changed')
            with self.assertRaises(ValueError):
                sources.check(entry,Path(tmp),True)
            self.assertEqual(path.read_bytes(),b'changed')

    def test_wealth(self):
        for ticker,end in cases.growth(2014,2024).items():
            self.assertAlmostEqual(cases.growth(2014,2019)[ticker]*cases.growth(2019,2024)[ticker]/100,
                                   end,delta=.02)
        with self.assertRaises(ValueError):
            cases.growth(2012,2019)
        self.assertEqual(cases.growth(2014,2024)['SPY'],339.38)

    def test_cases(self):
        result=cases.cases()
        self.assertEqual(result['sees_net_full_equity_estimate'],25.011)
        self.assertEqual(result['wells_loss_m']['0.1'],1440)
        self.assertEqual(result['pcc_offer_pe'],22.05)
        self.assertEqual(result['pcc_signing_pe'],22.99)

    def test_lab(self):
        cards=json.loads((ROOT/'docs/evidence.json').read_text())
        self.assertEqual(len(cards),10)
        for d,topic,note,url in cards:
            date.fromisoformat(d)
            self.assertTrue(topic and note and url.startswith('https://'))
        with tempfile.TemporaryDirectory() as tmp:
            page=lab.build(Path(tmp)).read_text()
            self.assertNotIn('/*CARDS*/',page)
            self.assertNotIn('<script src',page)

    def test_links(self):
        for p in ROOT.rglob('*.md'):
            for target in re.findall(r'\]\(([^)]+)\)',p.read_text()):
                if not target.startswith('https://'):
                    self.assertTrue((p.parent/target).is_file(),target)


@unittest.skipUnless((CODE/'buffett-archive').is_dir(),'Requires adjacent private archive')
class HistoricalInputs(unittest.TestCase):
    def test_reconstruction(self):
        rows=list(study.positions(CODE/'buffett-archive'))
        self.assertEqual(len(rows),24)
        self.assertEqual(len({(r['company'],r['year']) for r in rows}),24)
        split=list(study.bridge(rows,1990))
        self.assertEqual(len(split),5)
        self.assertEqual(next(r['net_shares'] for r in split if r['company']=='KO'),0)
        self.assertEqual(next(r['implied_price'] for r in study.bridge(rows,1989)
                              if r['company']=='KO'),Decimal('47.0041'))
        gains={r['company']:r['unrealized_change_k'] for r in study.bridge(rows,1991)}
        self.assertNotIn('GIL',gains)
        self.assertEqual(sum(gains.values()),1966996)
        self.assertEqual(round(100*gains['KO']/sum(gains.values()),1),80.1)

    def test_float(self):
        rows=list(study.float_table(CODE/'buffett-archive',Decimal('0.04')))
        self.assertEqual(sum(r['underwriting_m'] for r in rows),10534)
        self.assertEqual(sum(r['avg_m'] for r in rows),240449)
        self.assertEqual(sum(r['illustrative_income_m'] for r in rows),Decimal('9617.96'))

    def test_source_pins(self):
        for name,sha in [('buffett-archive',study.BUFFETT),('lynch-archive',study.LYNCH)]:
            if not (CODE/name).is_dir():
                self.skipTest(name)
            urls=re.findall(name+r'/blob/([0-9a-f]+)/([^#)]+)#L(\d+)',(ROOT/'docs/studies.md').read_text())
            self.assertTrue(urls)
            for pin,path,line in urls:
                self.assertEqual(sha,pin)
                data=subprocess.check_output(['git','-C',str(CODE/name),'show',pin+':'+path])
                self.assertTrue(data.splitlines()[int(line)-1].strip())
