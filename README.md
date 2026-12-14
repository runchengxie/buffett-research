# Buffett Research

[简体中文](README.zh-CN.md) · [Read online](https://runchengxie.github.io/buffett-research/en/)

How much did Apple matter to a portfolio copied from Berkshire’s letters? In a delayed simulation for 2018–2023, $100 grew to $205.39 with reported weights and $163.85 with equal weights. Removing Apple reversed the ranking. These are hypothetical pre-tax results.

- [What Berkshire paid and how splits change share counts](docs/studies.md)
- [Changes in the largest holdings](docs/holdings.md)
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
