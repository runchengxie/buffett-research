# What happens if you cap Apple at 20% in Berkshire’s top five?

[简体中文](holdings.zh-CN.md) · [Home](../README.md) · [Earlier positions](studies.md)

Starting with $100 at the end of 2017, a portfolio tracking the five largest holdings by disclosed market value each year ended 2023 at $225.59. SPY ended at $196.93. The difference was $28.66.

Apple’s opening weight rose from 9.34% to 60.76%. Capping direct Apple exposure at 20% at each reset and putting the excess into SPY reduced terminal wealth to $195.35, or $1.58 less than SPY. SPY itself holds Apple.

## A rule an individual could follow

Rank named holdings in the [2016 letter](https://www.berkshirehathaway.com/letters/2016ltr.pdf) by market value. Wells Fargo was first and Apple fifth. At the last close of 2017, allocate in proportion to those five reported values. Reset at the next year-end using the [2017 table](https://www.berkshirehathaway.com/letters/2017ltr.pdf). Continue through the [2021 table](https://www.berkshirehathaway.com/letters/2021ltr.pdf), always waiting a full year after the snapshot. This excludes holdings outside the table, including equity-method Kraft Heinz in 2017.

| Year | Opening Apple weight | Top five return | Replace Apple with SPY | SPY |
|---|---:|---:|---:|---:|
| 2018 | 9.34% | −11.34% | −11.26% | −4.57% |
| 2019 | 25.29% | 44.46% | 29.85% | 31.22% |
| 2020 | 34.42% | 18.97% | −3.05% | 18.33% |
| 2021 | 44.20% | 37.76% | 35.15% | 28.73% |
| 2022 | 60.03% | −20.04% | −15.11% | −18.18% |
| 2023 | 60.76% | 34.41% | 20.54% | 26.18% |
| Final USD |  | 225.59 | 154.49 | 196.93 |

Apple started 2020 at 34.42% of the portfolio. The portfolio gained 18.97% that year. Putting Apple’s allocation in SPY instead produced a 3.05% loss. In 2022 the same substitution cushioned the loss by 4.93 percentage points.

Annual percentage returns here have two decimal places. Using unrounded inputs moves each ending value by one cent. The [weighting study](weights.md) traces the difference year by year.

The model uses personal capital, fractional shares and dividends reinvested in each stock before fees and taxes. Berkshire B shares grew to $179.93 over the same period. They include interests in operating businesses such as insurance and railroads. The $45.66 gap cannot isolate the effect of [float](studies.md).

For a timing sensitivity, liquidate annually and charge 20% on total gains after carrying forward losses. This leaves $194.63. Charging the same rate on cumulative profits only at the end leaves $200.47, a $5.84 difference. This hypothetical pools dividends with other returns. Actual rebalancing can retain old lots.

### Holding each selection for two years

Invest a separate $100 each time and let weights drift for two years. Five of six portfolios beat SPY. Only one did after replacing Apple with SPY. Adjacent windows share one year of returns.

| Table | Years held | Top five | Replace Apple with SPY | SPY |
|---|---|---:|---:|---:|
| 2016 | 2018 to 2019 | 115.33 | 110.33 | 125.22 |
| 2017 | 2019 to 2020 | 167.65 | 119.80 | 155.27 |
| 2018 | 2020 to 2021 | 161.89 | 129.83 | 152.33 |
| 2019 | 2021 to 2022 | 113.02 | 115.77 | 105.33 |
| 2020 | 2022 to 2023 | 104.14 | 100.28 | 103.24 |
| 2021 | 2023 to 2024 | 177.52 | 154.92 | 157.59 |

## Gains from three long-term holdings

Select three names in hindsight, invest $100 at the end of 2016 using their relative weights and hold through 2024. The table was unavailable on the starting date. This measures hypothetical contributions.

| Stock | Initial dollars | Gain including dividends | Portfolio with SPY replacing this stock | Portfolio reallocating pro rata to the other two |
|---|---:|---:|---:|---:|
| Apple | 20.32 | 169.46 | 297.15 | 296.59 |
| Amex | 32.17 | 112.25 | 377.99 | 415.29 |
| Coca-Cola | 47.51 | 44.40 | 476.41 | 636.66 |

The three grew to $426.10 versus $299.34 for SPY. Coke earned $44.40. The same capital in SPY would have earned about $50.30 more. Figures round independently.

## Apple valuations around purchases and sales

Adjusting for [Apple’s four-for-one split](https://investor.apple.com/dividend-history/), average cost at year-end 2016 was $27.54. Increases in cost divided by net shares added imply $33.69 in 2017 and $42.57 in 2018. Relative to prior fiscal diluted EPS, these figures represent 11.95, 16.22 and 18.49 times earnings. Trades may offset within a year and the table includes other managers.

The [2020 letter](https://www.berkshirehathaway.com/2020ar/2020ar.pdf#page=8) reports approximately $11 billion of sale proceeds. The table shows a split-adjusted net reduction of 95.91 million shares. Buffett discusses the general account separately, so dividing these figures would be unreliable.

In 2024 the 13F aggregates fell from 905.56 million to 300 million shares. Divide quarter-end prices by the latest published full fiscal year diluted EPS, $6.13 through September and $6.08 in December.

| 2024 | Net reduction (10,000 shares) | Closing price ($) | Closing P/E |
|---|---:|---:|---:|
| Q1 | 11,619.16 | 171.48 | 27.97 |
| Q2 | 38,936.85 | 210.62 | 34.36 |
| Q3 | 10,000 | 233.00 | 38.01 |
| Q4 | 0 | 250.42 | 41.19 |

The largest reduction occurred in Q2. Q4 ended at the highest multiple with unchanged shares. Quarter-end quotes cannot establish trade prices or a sell threshold. Letter and 13F coverage differs, so the code keeps the two series separate.

## Reproduction

Run from the research repository. Six tables yield 90 observations with line numbers in the [financial rows](financial-rows.json). Source values use USD millions and portfolios start with $100.

```sh
python3 -m scripts.holdings docs/financial-rows.json "${DATA_ROOT:-$HOME/data}/buffett-research/holdings"
python3 -m unittest
```

[2018](https://www.berkshirehathaway.com/letters/2018ltr.pdf) · [2019](https://www.berkshirehathaway.com/letters/2019ltr.pdf) · [Apple FY2016](https://www.sec.gov/Archives/edgar/data/320193/000162828016020309/a201610-k9242016.htm) · [FY2018](https://www.sec.gov/Archives/edgar/data/320193/000032019318000145/a10-k20189292018.htm) · [FY2021](https://www.sec.gov/Archives/edgar/data/320193/000032019321000105/R32.htm) · [FY2024](https://www.apple.com/newsroom/pdfs/fy2024-q4/FY24_Q4_Consolidated_Financial_Statements.pdf) · [SEC 13F](https://www.sec.gov/Archives/edgar/data/1067983/000095012325002701/0000950123-25-002701-index.htm) · [Ezra’s Notes](https://holdings.ezrasnotes.com/m/berkshire-hathaway/stock/apple.html) · [BLARKAD](https://blarkad.com/manager/0001067983/cusip/037833100)

Quarterly figures use the two 13F aggregators above. Annual nominal total returns below use published two-decimal figures from Total Real Returns, accessed December 14, 2026. Individual dividends and the treatment of the IBM spin-off were not independently reconstructed.

[AAPL](https://totalrealreturns.com/n/AAPL) · [AXP](https://totalrealreturns.com/n/AXP) · [KO](https://totalrealreturns.com/n/KO) · [SPY](https://totalrealreturns.com/n/SPY) · [BRK-B](https://totalrealreturns.com/n/BRK-B) · [IBM](https://totalrealreturns.com/n/IBM) · [WFC](https://totalrealreturns.com/n/WFC) · [BAC](https://totalrealreturns.com/n/BAC) · [VZ](https://totalrealreturns.com/n/VZ) · [MCO](https://totalrealreturns.com/n/MCO)
