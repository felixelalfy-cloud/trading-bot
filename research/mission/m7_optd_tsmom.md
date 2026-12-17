# Option D: trend-following leg instead of TLT/gold rotation (17 Dec 2026, run K)

Factors, Monthly' (Moskowitz-Ooi-Pedersen, 58 futures, excess returns, 1985-05/2026; aqr.com data sets, fetched 17 Dec 2026).
Monthly test, 2005-15 / 2016-May 2026 (GLD exists from Nov 2004):
  D_live : 0.5 x vol-managed Nasdaq (min(1, 15% / 21d vol of QQQ) at each month-end, rest SHY) + 0.5 x rotation (better of TLT/GLD
           by 126d return if > 0, else SHY) - the frozen live rule (optd_shadow.weights), monthly returns, no band/fees (same for all).
  D_trend: same Nasdaq half + 0.5 x trend fund = SHY + TSMOM scaled to 10%/yr vol (ex-ante 36m sd) - 1.5%/yr fee (UCITS
           managed-futures funds charge ~1-2%).
  D_mix  : Nasdaq half + 0.25 rotation + 0.25 trend.
Pass (to change option D) = D_trend or D_mix Sharpe higher than D_live in BOTH halves by >= 0.10 (frozen rule needs a big reason).

| variant     | period   |   months |   cagr |   sharpe |   maxdd |
|:------------|:---------|---------:|-------:|---------:|--------:|
| D_live      | 2005-15  |      132 |   11.5 |     1.16 |    -8.9 |
| D_trend     | 2005-15  |      132 |   11   |     1.24 |    -7.7 |
| D_mix       | 2005-15  |      132 |   11.3 |     1.31 |    -6.8 |
| trend_alone | 2005-15  |      132 |   10.1 |     0.93 |   -11.7 |
| qqq         | 2005-15  |      132 |   10.7 |     0.66 |   -49.7 |
| D_live      | 2016-26  |      125 |   13   |     1.33 |   -16.2 |
| D_trend     | 2016-26  |      125 |    9.2 |     1.18 |    -9.6 |
| D_mix       | 2016-26  |      125 |   11.1 |     1.37 |   -10.4 |
| trend_alone | 2016-26  |      125 |    1.6 |     0.21 |   -21.4 |
| qqq         | 2016-26  |      125 |   20.7 |     1.1  |   -32.6 |

Correlation D_live vs trend leg (monthly): 0.26. Last month: 2026-05.

Per year (%):

|    p |   D_live |   D_trend |   D_mix |   trend_alone |   qqq |
|-----:|---------:|----------:|--------:|--------------:|------:|
| 2004 |      0.2 |       0.3 |     0.3 |           0.4 |   3   |
| 2005 |      4.9 |       5.7 |     5.3 |          11.6 |   1.6 |
| 2006 |     12.5 |      11.2 |    12   |          13.8 |   7.1 |
| 2007 |     23.8 |      20.4 |    22.2 |          21.2 |  19   |
| 2008 |      7.3 |       0.7 |     4.1 |          26.2 | -41.7 |
| 2009 |     13.4 |      10.6 |    12.2 |          -8.3 |  54.7 |
| 2010 |     21.1 |      13.7 |    17.4 |           9.3 |  20.1 |
| 2011 |     10.9 |       2.4 |     6.6 |          -0.2 |   3.5 |
| 2012 |      7.4 |       8.3 |     7.8 |          -0.7 |  18.1 |
| 2013 |      9.8 |      23.9 |    16.7 |          13   |  36.6 |
| 2014 |     18.1 |      16.2 |    17.2 |          15.9 |  19.2 |
| 2015 |     -0.5 |       9.9 |     4.6 |          13.9 |   9.4 |
| 2016 |      3.7 |      -1.2 |     1.3 |          -8.1 |   7.1 |
| 2017 |     17.9 |      17   |    17.5 |           3.2 |  32.7 |
| 2018 |     -0.1 |      -1.5 |    -0.8 |          -8   |  -0.1 |
| 2019 |     21.7 |      17.9 |    19.8 |           7.1 |  39   |
| 2020 |     16   |       7.6 |    11.8 |          -3.1 |  48.4 |
| 2021 |      4.9 |       7.7 |     6.4 |          -5.3 |  27.4 |
| 2022 |    -15   |      -5.8 |   -10.4 |           9   | -32.6 |
| 2023 |     21.2 |      17.6 |    19.5 |          -2.5 |  54.9 |
| 2024 |     25   |      13.4 |    19.1 |           4.7 |  25.6 |
| 2025 |     37.4 |      10.2 |    23.1 |           5.9 |  20.8 |
| 2026 |     11.1 |      16.4 |    13.8 |          16.5 |  20.3 |

Verdict: FAIL (option D unchanged). Trend leg alone (10% vol, after 1.5%/yr fee): Sharpe 0.93 (2005-15) but 0.21 (2016-26).
D_trend vs D_live Sharpe +0.08 / -0.15; D_mix +0.15 / +0.04 (needs +0.10 in both). D_mix does cut the worst drawdown
(-16.2 -> -10.4% in 2016-26, 2022 -10% vs -15%) for ~2%/yr less return -> a risk choice, not an edge; would also need a UCITS
managed-futures fund at IBKR (extra product, ~1-2% fee). Monthly returns, no band/fees: absolute numbers above the live yardstick.
