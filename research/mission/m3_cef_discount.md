# CEF discount mean reversion (17 Dec 2026, run N)

17 Dec 2026 (worker, run N): closed-end fund discount mean reversion (NEW data: Yahoo NAV tickers X<sym>X).
Universe: 76 US-listed CEFs with daily NAV on Yahoo since ~2005 (equity, muni, credit, utility, option-income; list from probe;
survivors only = bias, see md). Discount D = close / NAV - 1 (both unadjusted). Signal z = (D - mean252(D)) / std252(D), computed
with data up to day t-1 (NAV is published after the close), traded at the close of day t. Pre-registered:
 M: month-end rebalance, long the 20% with the LOWEST z (cheapest vs own history), equal weight, 1 month.
 W: same, weekly (Friday) rebalance.
Benchmark EW = all CEFs equal weight (the CEF beta). Edge = cheap - EW (daily). Cost 0.10%/side on turnover (CEF spreads).
Pass = cheap-minus-EW Sharpe >= 0.8 and t >= 2 in BOTH 2006-15 and 2016-26 after costs; then check long-only vs QQQ.

| freq   | period   |   edge_cagr |   edge_sharpe |   edge_t |   edge_dd |   cheap_cagr |   cheap_sharpe |   cheap_dd |   ew_cagr |   ew_sharpe |   alpha_qqq |   alpha_t |   beta |   turn_yr |
|:-------|:---------|------------:|--------------:|---------:|----------:|-------------:|---------------:|-----------:|----------:|------------:|------------:|----------:|-------:|----------:|
| M      | 2006-15  |         4.5 |          0.75 |     2.39 |     -15.8 |         13.2 |           0.7  |      -55.8 |       8.5 |        0.53 |         5.2 |      1.17 |   0.69 |      11.2 |
| M      | 2016-26  |         1.3 |          0.32 |     1.05 |     -14.3 |         10   |           0.67 |      -49.1 |       8.7 |        0.64 |         2   |      0.53 |   0.47 |      10.6 |
| M      | all      |         2.8 |          0.55 |     2.53 |     -15.8 |         11.5 |           0.69 |      -55.8 |       8.6 |        0.58 |         3.3 |      1.12 |   0.57 |      10.9 |
| W      | 2006-15  |         8.2 |          1.43 |     4.5  |      -5.9 |         17.1 |           0.86 |      -50.4 |       8.5 |        0.53 |         8.5 |      1.89 |   0.7  |      34   |
| W      | 2016-26  |         4.5 |          1    |     3.3  |      -5.9 |         13.5 |           0.9  |      -42   |       8.6 |        0.63 |         5.1 |      1.46 |   0.46 |      30.3 |
| W      | all      |         6.3 |          1.22 |     5.58 |      -5.9 |         15.2 |           0.87 |      -50.4 |       8.5 |        0.57 |         6.4 |      2.24 |   0.57 |      32.1 |

M edge per year %: 2006:-0.2, 2007:0.3, 2008:12.3, 2009:9.5, 2010:15.2, 2011:-6.1, 2012:5.5, 2013:-0.8, 2014:4.0, 2015:6.1, 2016:-0.8, 2017:0.9, 2018:0.3, 2019:-1.4, 2020:-1.5, 2021:1.6, 2022:9.5, 2023:0.6, 2024:2.8, 2025:0.3, 2026:3.6

W edge per year %: 2006:1.1, 2007:6.7, 2008:28.8, 2009:9.5, 2010:16.6, 2011:-1.1, 2012:7.8, 2013:-0.8, 2014:4.1, 2015:7.8, 2016:5.6, 2017:-0.9, 2018:-0.4, 2019:0.5, 2020:16.4, 2021:6.1, 2022:12.8, 2023:-1.9, 2024:4.9, 2025:-1.4, 2026:7.6

Verdict (with m3_cef_robust.md): monthly M = FAIL (2016-26 Sharpe 0.32). Weekly W PASSES the pre-registered bar (edge Sharpe 1.43 / ~1.0,
t 4.5 / 3.2, after 0.10%/side, ~32x turnover/yr) and holds across weekday, lookback 126-504, pick share 20-33%. BUT two red flags:
(1) cost: at 0.20%/side the 2016-26 edge falls to Sharpe 0.32 (t 1.0) -> depends on tight CEF spreads; (2) lag 2 days halves it
(0.94 / 0.39) -> part of the edge is short-term price reversal of illiquid funds. Survivors only (76 funds alive today).
Long-only cheap basket: beta 0.5-0.7, max DD -42..-50%, alpha vs QQQ t 1.5-1.9 -> NOT a standalone sleeve. Next: liquid-only + spread check.
