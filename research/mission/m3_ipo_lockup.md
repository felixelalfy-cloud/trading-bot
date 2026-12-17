# IPO lock-up expiry event study (17 Dec 2026, run N)

17 Dec 2026 (worker, run N): IPO lock-up expiry (Field & Hanka 2001: insiders may sell after ~180 days -> price falls around it).
NEW data: Nasdaq IPO calendar (ipo_priced.csv, 2008-2026). Universe fixed in advance: operating-company IPOs (no SPACs / units /
'Acquisition' / warrants), offer >= $100M, offer price >= $5. Lock-up expiry assumed = priced date + 180 calendar days -> first
trading day on/after (most US lock-ups are 180 days; some differ -> noise dilutes, does not bias the sign).
Event returns vs IWM (small-cap beta-1 proxy): window A = close of day -5 to close of day 0 (expiry day), B = day -1 to +1,
C = day 0 to +5 (post). Prices: yfinance adjusted closes (delisted IPOs missing -> failed firms missing, which biases AGAINST
a short). Pass for a paper SHORT sleeve: window A mean excess <= -1% with clustered-by-month t <= -2 in BOTH 2010-17 and 2018-26,
after 0.10%/side, and enough events (>= 20/yr).

| period   |   n |   per_yr |   A_pct |   A_t |   B_pct |   B_t |   C_pct |   C_t |   A_short_net_pct |   A_hit_down |
|:---------|----:|---------:|--------:|------:|--------:|------:|--------:|------:|------------------:|-------------:|
| 2010-17  | 255 |       32 |   -0.9  | -0.53 |    0.1  |  0.88 |   -0.11 |  0.16 |              0.7  |         0.57 |
| 2018-26  | 585 |       65 |   -0.12 |  0.37 |    0.77 |  0.64 |    0.66 | -0.01 |             -0.08 |         0.5  |
| 2021-26  | 433 |       72 |    0.23 |  0.8  |    0.86 |  1.16 |    1.35 |  0.82 |             -0.43 |         0.48 |

## By run-up since IPO

| period   | group       |   n |   A_pct |   A_t |
|:---------|:------------|----:|--------:|------:|
| 2010-17  | run-up > 0  | 140 |   -1.32 | -2.4  |
| 2010-17  | run-up <= 0 | 115 |   -0.39 |  0.52 |
| 2018-26  | run-up > 0  | 237 |   -1.94 | -1.14 |
| 2018-26  | run-up <= 0 | 348 |    1.13 |  2    |

## Window A per year (mean %, n)

|   exp |   mean |   count |
|------:|-------:|--------:|
|  2009 |   3.09 |       1 |
|  2010 |  -2.1  |      32 |
|  2011 |  -1.34 |      32 |
|  2012 |   0.87 |      19 |
|  2013 |   0.72 |      30 |
|  2014 |  -1.09 |      47 |
|  2015 |  -1.25 |      38 |
|  2016 |   1.38 |      22 |
|  2017 |  -2.51 |      35 |
|  2018 |  -0.35 |      52 |
|  2019 |  -2.7  |      56 |
|  2020 |   0.07 |      44 |
|  2021 |  -0.98 |     161 |
|  2022 |   0.07 |      73 |
|  2023 |   1.34 |      15 |
|  2024 |  -0.46 |      46 |
|  2025 |  -0.44 |      48 |
|  2026 |   3.02 |      90 |

Verdict: FAIL. 841 IPOs with clean prices (of 1,730 operating-company IPOs >= $100M). Window -5..0 vs IWM: -0.90% (2010-17, month-clustered
t -0.5), -0.12% (2018-26), +0.23% (2021-26); hit rate 50-57%. Not tradable after 0.10%/side. Post-hoc only: IPOs with a run-up since
listing fall into expiry in both periods (-1.3% t -2.4 / -1.9% t -1.1) -> watch, not a rule (half the sample, chosen after looking).
Caveats: 180-day lock-up assumed (real terms vary), ~half the IPOs lack Yahoo data (delisted / renamed).
