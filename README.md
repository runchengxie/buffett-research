# Buffett Research

[简体中文](README.zh-CN.md) · [Read online](https://runchengxie.github.io/buffett-research/en/)

What if you bought the 15 largest stocks listed in Berkshire’s shareholder letters? Would you do better splitting the money equally or following Berkshire’s reported weights?

I waited a year after each fiscal year-end before using that table. Over 2018–2023, $100 grew to $205.39 at reported weights and $163.85 at equal weights. Take Apple out of both portfolios and equal weighting wins. The simulation reinvests dividends and excludes taxes and trading costs.

- [What Berkshire paid and how splits change share counts](docs/studies.md)
- [Capping Apple in a top-five portfolio](docs/holdings.md)
- [Reported weights and the Apple comparison](docs/weights.md)
- [What happened after Berkshire sold](docs/exits.md)
- [Long holding periods and switching out of Coca-Cola](docs/decades.md)

## Reproduce the tables

Run from the repository root with Python 3.11 or later. These steps work offline.

```sh
python3 -m unittest
python3 scripts/study.py docs/financial-rows.json "${DATA_ROOT:-$HOME/data}/buffett-research/study"
```

[Financial rows](docs/financial-rows.json) contain selected figures from [Berkshire’s letters](https://www.berkshirehathaway.com/letters/letters.html). Keys identify the edition and row in the transcription, not a PDF page. Each study lists its assumptions and commands. Price simulations require separate market downloads. See [methods](docs/methods.md) for the source checks and valuation exercise.

## Website

With Node.js 24, run `npm ci --ignore-scripts` and `npm run build`. Serve `_site/` with `python3 -m http.server 8136 --directory _site`. GitHub Actions publishes the site on pushes to main.
