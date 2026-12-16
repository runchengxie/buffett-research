# Following Berkshire with and without Apple

[简体中文](weights.zh-CN.md) · [Home](../README.md) · [Post-sale returns](exits.md)

Apple represented 5.81% of the equity table at the end of 2016, against 11.05% for IBM. Two years later Apple was 23.31% and Berkshire had exited IBM. How much did this choice matter to a portfolio using reported weights?

## Two paths to a large holding

Berkshire had already invested $10.856 billion in IBM at [year-end 2011](https://www.berkshirehathaway.com/letters/2011ltr.pdf), 79% of its 2016 basis. It added about $1.476 billion in 2014. The implied price fell the following year but the multiple rose as prior fiscal EPS fell from $14.94 to $11.90.

Berkshire held about 9.81 million Apple shares by [March 2016](https://www.macrumors.com/2016/05/16/berkshire-hathaway-stake-in-apple/). Buffett described the general account buying from late 2016 through mid-2018 and a separate smaller position in the [2020 letter](https://www.berkshirehathaway.com/2020ar/2020ar.pdf#page=8). The company totals include decisions by other managers.

| Stock and year | Net basis added ($100m) | Estimated price ($) | Prior fiscal diluted EPS ($) | Implied P/E | Weight in full table |
|---|---:|---:|---:|---:|---:|
| IBM 2011 | 108.56 | 169.87 | 11.52 | 14.75 | 15.26% |
| IBM 2012 | 8.24 | 195.75 | 13.06 | 14.99 | 14.88% |
| IBM 2014 | 14.76 | 166.78 | 14.94 | 11.16 | 10.51% |
| IBM 2015 | 6.34 | 156.09 | 11.90 | 13.12 | 9.93% |
| Apple 2016 | 67.47 | 110.17 | 9.22 | 11.95 | 5.81% |
| Apple 2017 | 142.14 | 134.77 | 8.31 | 16.22 | 16.54% |
| Apple 2018 | 150.83 | 170.26 | 9.21 | 18.49 | 23.31% |

In 2017 the estimated Apple purchase price rose about 22% despite lower prior fiscal earnings. Both EPS and the multiple rose in 2018. Apple shares use pre-2020 split units. Divide first-year cost by shares and subsequent changes in cost by net additions. Round trips can distort estimates. The CSV also covers IBM's smaller changes in 2013 and 2016. The 2013 cost change equaled one reporting unit of $1 million, so the price is omitted.

Thirteen names first appeared in this sample after the initial 2016 list. Median cost at first appearance was $2.23 billion. Only Bank of America and Verizon made the top five during observation, both immediately. Berkshire started the bank investment in 2011 and [exercised warrants in 2017](https://www.berkshirehathaway.com/2017ar/201710-K.pdf#page=77). Annual rankings cannot identify typical first orders.

## Same names, different weights

Each portfolio starts with $100 and rebalances annually. One follows the relative market values in the letter. The other divides the money equally among the same stocks. Both reinvest dividends in the issuing company. The table shows ending values after six years, before taxes and trading costs.

| Universe | Reported 2017–22 | Equal | Delayed 2018–23 | Equal |
|---|---:|---:|---:|---:|
| Top 15 | 200.27 | 155.69 | 205.39 | 163.85 |
| Exclude Apple and rescale | 136.32 | 139.90 | 136.84 | 147.47 |
| Top 10 | 206.23 | 169.13 | 207.05 | 158.44 |
| Top 5 | 218.05 | 179.31 | 225.58 | 203.15 |
| Exclude overseas names | 200.22 | 152.56 | 206.44 | 161.46 |
| SPY | 189.96 | 189.96 | 196.94 | 196.94 |

The first pair uses snapshots before publication. The delayed pair waits one year. Differences across pairs also reflect different market years.

In the last two columns, the top 15 at reported weights beat equal weighting by $41.54 and SPY by $8.45. Remove Apple and redistribute the money under each rule, and equal weighting leads by $10.64. Differences use unrounded values. Both top-five portfolios beat SPY.

### Why do the top-five results differ by a cent?

The [top-five study](holdings.md) uses annual percentage returns published to two decimal places. Here we take ratios of adjusted closes. For example, the 2023 SPY return of about 26.17578% enters the other study as 26.18%. Both studies use the same six tables with the same one-year delay.

On December 16, 2026 I rounded the annual percentage returns before weighting and compounding. All 30 stock-year inputs and six SPY returns then matched the other study. The portfolio moved from $225.58 to $225.59 and SPY from $196.94 to $196.93. The replication command writes both paths to `weights/rounding.csv`. The final column lists any symbols whose rounded inputs still differ.

Six tables contain 28 companies across 90 rows. Normalize within the named positions only, excluding other holdings and equity-method investments. Five overseas names use USD-traded proxies with a separate exclusion test. USG converted to cash at $43.50 in 2019 with zero subsequent interest. Include its $0.50 special dividend in 2018. Approximate 2016 and 2018 closes from market value divided by shares and infer the 2017 close of $38.56 from proxy award values and counts.

## Selling low-basis holdings

Start each holding at $100 at year-end 2013. Coke's basis was just $7.86. A 21% charge on the gain leaves $80.65 to buy SPY. Liquidate both paths after tax at the end of 2025.

| Stock | Available after sale | Hold through 2025 | Switch to SPY through 2025 |
|---|---:|---:|---:|
| Coke | 80.65 | 190.92 | 299.13 |
| Amex | 80.96 | 374.06 | 300.29 |
| Moody's | 81.69 | 576.06 | 302.98 |

Advance the starting date a year at a time and hold for five years. Negative dollar gaps favor switching to SPY.

| Year-end window | Coke | Amex | Moody's |
|---|---:|---:|---:|
| 2013 to 2018 | −4.38 | −21.24 | 39.24 |
| 2014 to 2019 | −3.87 | −11.34 | 81.82 |
| 2015 to 2020 | −25.18 | 4.35 | 96.98 |
| 2016 to 2021 | −30.46 | 23.78 | 179.17 |
| 2017 to 2022 | 12.98 | 11.20 | 41.50 |
| 2018 to 2023 | −31.69 | 19.51 | 83.60 |
| 2019 to 2024 | −36.31 | 60.58 | 24.58 |
| 2020 to 2025 | −22.52 | 116.43 | 6.05 |

Coke led in one of eight windows and Moody's in all eight. In the last window Moody's lagged by $11.95 before tax and led by $6.05 in the 21% scenario. Tax changes the amount reinvested from dividends too. Neighboring windows share four years.

Run independent scenarios with constant rates of zero, 21% and 35%. Reinvest net distributions at the ex-date close and add them to basis. Losses receive no refund. Approximate basis from disclosures and carry the 2021 per-share basis into shorter scenarios beginning in 2022–24. Actual corporate dividend deductions and changes in tax law are outside this model.

## Sources and reproduction

Prices and distributions retrieved December 14, 2026. URLs and file hashes are saved locally.

[Berkshire](https://www.berkshirehathaway.com/letters/letters.html) · [IBM 2010–12](https://www.sec.gov/Archives/edgar/vprr/0504/13000428.pdf#page=140) · [IBM 2013–14](https://www.sec.gov/Archives/edgar/data/51143/000110465915003332/a15-2313_18k.htm) · [IBM 2015](https://www.sec.gov/Archives/edgar/data/51143/000110465916090410/a16-1789_18k.htm) · [Apple 2015–16](https://www.sec.gov/Archives/edgar/data/320193/000162828016020309/a201610-k9242016.htm) · [Apple 2017](https://www.sec.gov/Archives/edgar/data/320193/000032019318000145/a10-k20189292018.htm) · [USG 2017](https://www.sec.gov/Archives/edgar/data/757011/000120677418001023/usg_courtesy-pdf.pdf) · [USG 2019](https://www.sec.gov/Archives/edgar/data/757011/000075701119000030/usg_ex991x04242019.htm) · [BNY](https://www.bny.com/corporate/global/en/about-us/newsroom/press-release/bny-announces-planned-change-of-stock-ticker-symbol-to-bny-130465.html) · [Yahoo Finance](https://finance.yahoo.com/quote/SPY/history/)

```sh
python3 -m scripts.weights docs/financial-rows.json "${DATA_ROOT:-$HOME/data}/buffett-research" --fetch
python3 -m unittest
```
