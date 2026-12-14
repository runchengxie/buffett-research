# Reproduction and exercise

[简体中文](methods.zh-CN.md) · [Studies](studies.md) · [Home](../README.md)

## Price the company first

Open the locally built lab.zh-CN.html and enter your earnings multiple. The Chinese exercise uses the [May 28, 2015 PCC filing](https://www.sec.gov/Archives/edgar/data/79958/000007995815000035/0000079958-15-000035-index.htm). Then read the [negotiation history](https://www.sec.gov/Archives/edgar/data/79958/000119312515313151/d54109dprem14a.htm). Buffett offered a price privately on July 9. Berkshire announced it on [August 10](https://www.berkshirehathaway.com/news/aug1015.pdf), so that release stays out of July 9 search results.

Retrieval covers [ten editorial notes with bilingual keywords](evidence.json). Filtering precedes binary TF-IDF cosine scoring. The top five matches use Chinese bigrams and English words. Synonyms and individual Chinese characters may be missed. Dates refer to announcements, filings or web publication at day resolution. Notes were written later and web pages may have changed. Answer and future material remain in the offline file. The date gate applies only to retrieval. No generative model or separate project database is used.

## Sources and gaps

Checked the [Wesco index](https://www.berkshirehathaway.com/wesco/WescoHome.html) and [The Oracle’s Classroom](https://theoraclesclassroom.com/archives/) on December 14, 2026. The [manifest](sources.json) covers 52 PDFs with distinct hashes and 2,285 pages.

- Twelve Blue Chip filings span 1970–1979. The paired 1974 and 1976 copies may overlap.
- Thirteen official Munger letters cover 1997–2009. The 26 other Wesco files include meeting coverage and a reinsurance agreement. By filename, 1979–1983, 1989 and 1995 remain absent within 1970–2010. Letters cannot substitute for full reports.
- One 1988 Coca-Cola annual report. Page references count PDF pages.

The three scans without text layers total 86 pages. Wesco 1996 page 43 was visually confirmed blank. Hashes check copy identity. OCR is for discovery and has not been proofread throughout. PDFs live under originals and OCR under ocr.

## Calculation scope

Positions use a [pinned Buffett revision](https://github.com/runchengxie/buffett-archive/tree/4a242ecff90bd3ab472bd9b73f8ec1e27226f5f0/library/letters). Retain the original Git objects. Before switching to a history-free clone, verify identical files and update the pin. Lynch materials link to a [fixed revision](https://github.com/runchengxie/lynch-archive/tree/e9d776c314a6683ec59115ad3f1fa08f26357f5c) without copying books.

positions.csv contains year-end observations. bridge.csv matches adjacent years only and adjusts for splits. Codes are research identifiers. Both files use USD thousands for cost and market value. Unrealized change equals market value change less cost change. float.csv uses USD millions. Set --rate to override 4%. Rebuilding in the same directory updates the named outputs.

The oil comparisons start at year-end 2014. Compound dividend-reinvested percentages for [ExxonMobil and SPY](https://totalrealreturns.com/n/XOM,SPY) and [ConocoPhillips](https://totalrealreturns.com/n/COP) before investor taxes or trading costs. Two-decimal annual inputs introduce rounding error.

## Run

Use Python 3.11+ and Git from the repository root. Fetching requires curl. OCR requires Poppler and English Tesseract. Omit --fetch to verify downloaded originals only. Browser tests require Playwright and Chromium.

```sh
root="${DATA_ROOT:?}/investment-research"
python3 scripts/sources.py "$root" --fetch --ocr
python3 scripts/study.py "${CODE_ROOT:?}/buffett-archive" "$root/study"
python3 scripts/cases.py
python3 scripts/lab.py "$root"
python3 -m unittest
node tests/browser.cjs "$root/lab.zh-CN.html"
```
