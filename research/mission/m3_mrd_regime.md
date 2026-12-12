| sym   | period   | regime       |   days |   mean_bp |    t |   hit |
|:------|:---------|:-------------|-------:|----------:|-----:|------:|
| QQQ   | 2005-15  | above SMA200 |    685 |       2.1 | 0.5  |    53 |
| QQQ   | 2005-15  | below SMA200 |    216 |      34.9 | 2.36 |    54 |
| QQQ   | 2016-26  | above SMA200 |    689 |      16.4 | 3.47 |    58 |
| QQQ   | 2016-26  | below SMA200 |    177 |      46.5 | 2.51 |    54 |
| SMH   | 2005-15  | above SMA200 |    599 |       2.8 | 0.5  |    49 |
| SMH   | 2005-15  | below SMA200 |    364 |      27.7 | 2.5  |    54 |
| SMH   | 2016-26  | above SMA200 |    755 |      24.2 | 3.32 |    58 |
| SMH   | 2016-26  | below SMA200 |    169 |      79.2 | 2.83 |    59 |
| XLK   | 2005-15  | above SMA200 |    681 |       1.1 | 0.28 |    53 |
| XLK   | 2005-15  | below SMA200 |    247 |      20.3 | 1.45 |    53 |
| XLK   | 2016-26  | above SMA200 |    704 |      15.6 | 2.91 |    59 |
| XLK   | 2016-26  | below SMA200 |    153 |      73.8 | 3.11 |    57 |

pooled 3 ETFs:
| period   | regime       |   days |   mean_bp |
|:---------|:-------------|-------:|----------:|
| 2005-15  | above SMA200 |   1965 |       2   |
| 2005-15  | below SMA200 |    827 |      27.4 |
| 2016-26  | above SMA200 |   2148 |      18.9 |
| 2016-26  | below SMA200 |    499 |      65.9 |
2005-15: live Sharpe 0.64, only above-SMA200 entries 0.16
2016-26: live Sharpe 1.37, only above-SMA200 entries 1.08

Verdict (12 Dec 2026, worker): keep live rule. Below-SMA200 dip entries are MRD's BEST trades, not its worst:
pooled +27 bp/day (2005-15) and +66 bp/day (2016-26) vs +2 / +19 bp above SMA200; t 1.5-3.1 per ETF, positive in all 6 cells.
Dropping them would cut Sharpe 0.64 -> 0.16 (unseen) and 1.37 -> 1.08. Matches the VIX finding: MRD earns in stress.
Implication for the forward test: Dec 2026 (all 3 ETFs below SMA200) is historically MRD's strongest regime, but also the most volatile
(bigger swings per trade both ways). Do not judge the strategy on a few weeks.
