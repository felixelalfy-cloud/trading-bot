# MRD over mega-cap earnings reaction days (17 Dec 2026, run N)

17 Dec 2026 (worker, run N): MRD dip-buys held over a mega-cap EARNINGS reaction day (AAPL MSFT NVDA AMZN GOOGL META AVGO; Yahoo
timestamps from the pead_yahoo_groups cache, reaction day via tools/pead.reaction_day). MRD signal (live rule proxy: IBS < 0.3 or RSI2 < 20,
close > SMA200) on QQQ/SMH/XLK; next-day return split by 'next day is a mega-cap reaction day' vs not. A big gap in either group
would suggest skipping or doubling such entries. Periods 2014-19 / 2020-26.

| sym   | period   | group                    |   n |   next_bp |     t |
|:------|:---------|:-------------------------|----:|----------:|------:|
| QQQ   | 2014-19  | next day = mega earnings |  25 |      -5.2 | -0.21 |
| QQQ   | 2014-19  | other                    | 360 |      11.6 |  2.05 |
| QQQ   | 2020-26  | next day = mega earnings |  41 |      30.8 |  1.11 |
| QQQ   | 2020-26  | other                    | 410 |      23.3 |  3.69 |
| SMH   | 2014-19  | next day = mega earnings |  24 |      32   |  1.08 |
| SMH   | 2014-19  | other                    | 367 |      11.5 |  1.47 |
| SMH   | 2020-26  | next day = mega earnings |  41 |      68.9 |  1.3  |
| SMH   | 2020-26  | other                    | 441 |      29.7 |  2.97 |
| XLK   | 2014-19  | next day = mega earnings |  27 |       1.7 |  0.07 |
| XLK   | 2014-19  | other                    | 369 |      12.5 |  2.26 |
| XLK   | 2020-26  | next day = mega earnings |  36 |      56.2 |  1.45 |
| XLK   | 2020-26  | other                    | 417 |      18   |  2.47 |

Verdict: no filter. Dip-buys held into a mega-cap earnings day: 2014-19 weaker for QQQ/XLK (-5 / +2 bp vs +12 / +13), stronger for SMH;
2020-26 stronger for all three (+31..+69 vs +18..+30 bp). Small n (24-41 per cell), t <= 1.5, sign flips by period. Keep MRD unchanged.
