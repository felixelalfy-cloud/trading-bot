| name                | period          |   cagr |   sharpe |   maxdd |     t |
|:--------------------|:----------------|-------:|---------:|--------:|------:|
| MRD                 | 2000-02         |   -3.4 |     0.04 |   -35.7 |  0.06 |
| MRD                 | 2000-04         |    5.9 |     0.35 |   -35.7 |  0.79 |
| MRD                 | 2006-15 (check) |    8.8 |     0.72 |   -15.8 |  2.26 |
| ROT proxy (0.5)     | 2000-02         |    5.2 |     0.94 |    -6.7 |  1.63 |
| ROT proxy (0.5)     | 2000-04         |    2.7 |     0.46 |   -11.2 |  1.02 |
| ROT proxy (0.5)     | 2006-15 (check) |    4.8 |     0.63 |   -13.3 |  1.98 |
| MRD + 0.5 ROT proxy | 2000-02         |    1.9 |     0.21 |   -31.5 |  0.36 |
| MRD + 0.5 ROT proxy | 2000-04         |    8.9 |     0.47 |   -31.5 |  1.04 |
| MRD + 0.5 ROT proxy | 2006-15 (check) |   14.1 |     0.97 |   -18.9 |  3.08 |
| QQQ                 | 2000-02         |  -35.8 |    -0.6  |   -83   | -1.03 |
| QQQ                 | 2000-04         |  -15.1 |    -0.18 |   -83   | -0.39 |
| QQQ                 | 2006-15 (check) |   11.8 |     0.62 |   -53.4 |  1.97 |

MRD+ROT proxy per year %:
|    |   2000 |   2001 |   2002 |   2003 |   2004 |
|---:|-------:|-------:|-------:|-------:|-------:|
|  0 |      6 |   15.1 |  -13.4 |   43.4 |    0.8 |

Verdict (12 Dec 2026, worker): proxies are valid (2006-15 combo Sharpe 0.97 = live backtest ~0.96-1.01). In 2000-02 ROT earned +5.2%/yr
(Sharpe 0.94) but only partly offsets MRD: paper core 2000-02 +1.9%/yr, max DD -31.5% (2002: -13.4%), 2000-04 +8.9%/yr vs QQQ -15%/yr.
=> Realistic worst case for the paper core is ~-30% drawdown, not -20%. Still far better than Nasdaq (-83%).
