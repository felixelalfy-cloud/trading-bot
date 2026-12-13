# Ratio mean reversion on linked pairs (13 Dec 2026)

Ratio mean reversion on economically linked pairs (13 Dec 2026, worker). Pairs fixed in advance: GLD/SLV, GLD/GDX,
XLE/USO, EWA/EWC, XLK/SMH, IEF/TLT. Signal: z-score of log ratio vs 20-day mean/sd; |z| > 2 -> long the cheap leg,
short the rich leg (dollar neutral, 0.5/0.5), exit when |z| < 0.5 or after 10 days. Cost 0.03%/side per leg.
Halves 2007-16 / 2017-26. Pass = Sharpe >= 0.8 and t >= 2 both halves.

| pair    | period   |   cagr |   sharpe |   maxdd |     t |   days_in |
|:--------|:---------|-------:|---------:|--------:|------:|----------:|
| GLD/SLV | 2007-16  |   -2   |    -0.26 |   -24.8 | -0.81 |       835 |
| GLD/SLV | 2017-26  |   -3.9 |    -0.55 |   -40.8 | -1.72 |       798 |
| GLD/GDX | 2007-16  |   -0.8 |    -0.04 |   -17.5 | -0.13 |       790 |
| GLD/GDX | 2017-26  |    3.7 |     0.5  |   -13   |  1.57 |       713 |
| XLE/USO | 2007-16  |   -5   |    -0.61 |   -41.3 | -1.91 |       867 |
| XLE/USO | 2017-26  |   -2.5 |    -0.18 |   -32.7 | -0.58 |       714 |
| EWA/EWC | 2007-16  |    1.5 |     0.29 |   -20.7 |  0.91 |       794 |
| EWA/EWC | 2017-26  |    1.8 |     0.6  |    -3.6 |  1.89 |       686 |
| XLK/SMH | 2007-16  |    2.1 |     0.52 |    -9.6 |  1.63 |       842 |
| XLK/SMH | 2017-26  |   -0.9 |    -0.16 |   -19.5 | -0.5  |       879 |
| IEF/TLT | 2007-16  |   -0.9 |    -0.33 |   -10.2 | -1.04 |       784 |
| IEF/TLT | 2017-26  |    1   |     0.39 |    -5.5 |  1.24 |       840 |
