# Crypto calendar effects (17 Dec 2026, run K)

Daily UTC closes (Yahoo BTC-USD, ETH-USD). Tests fixed in advance: (a) day-of-week (7 cells per coin), (b) weekend (Fri close ->
Sun close) vs weekdays, (c) turn of month (last day + first 3 days). Alpaca crypto cost ~0.15-0.25%/side taker -> 0.40% round trip
per trade. Halves: 2015-20 / 2021-26 (ETH from 2018). Pass = same sign, t >= 2.5 in both halves (7 weekday cells = multiple tests)
AND mean > 0.40% per trade (one trade per signal day/window).

Gross per trade (before the 0.40% round trip):

|                                       |   ('mean_pct', '2015-20') |   ('mean_pct', '2021-26') |   ('t', '2015-20') |   ('t', '2021-26') |
|:--------------------------------------|--------------------------:|--------------------------:|-------------------:|-------------------:|
| ('BTC-USD', 'dow Fri')                |                      0.36 |                      0.03 |               1.78 |               0.16 |
| ('BTC-USD', 'dow Mon')                |                      0.71 |                      0.25 |               3.32 |               1.19 |
| ('BTC-USD', 'dow Sat')                |                      0.38 |                     -0.01 |               2.03 |              -0.12 |
| ('BTC-USD', 'dow Sun')                |                     -0.02 |                      0.19 |              -0.14 |               1.42 |
| ('BTC-USD', 'dow Thu')                |                      0.29 |                     -0.32 |               1.02 |              -1.79 |
| ('BTC-USD', 'dow Tue')                |                      0.12 |                     -0.06 |               0.53 |              -0.37 |
| ('BTC-USD', 'dow Wed')                |                      0.14 |                      0.38 |               0.61 |               1.97 |
| ('BTC-USD', 'turn of month (-1..+3)') |                      2.98 |                      0    |               3.5  |               0.01 |
| ('BTC-USD', 'weekend Fri->Sun')       |                      0.34 |                      0.17 |               1.46 |               1.1  |
| ('ETH-USD', 'dow Fri')                |                      0.65 |                     -0.06 |               1.72 |              -0.25 |
| ('ETH-USD', 'dow Mon')                |                      0.28 |                      0.26 |               0.71 |               0.96 |
| ('ETH-USD', 'dow Sat')                |                      0.83 |                      0.14 |               2.85 |               0.91 |
| ('ETH-USD', 'dow Sun')                |                     -0.01 |                      0.26 |              -0.03 |               1.34 |
| ('ETH-USD', 'dow Thu')                |                     -0.27 |                     -0.35 |              -0.55 |              -1.46 |
| ('ETH-USD', 'dow Tue')                |                      0.05 |                     -0.1  |               0.11 |              -0.49 |
| ('ETH-USD', 'dow Wed')                |                     -0.11 |                      0.61 |              -0.28 |               2.33 |
| ('ETH-USD', 'turn of month (-1..+3)') |                      1.3  |                      1.21 |               1.78 |               1.3  |
| ('ETH-USD', 'weekend Fri->Sun')       |                      0.41 |                      0.4  |               1.84 |               1.62 |

Passing cells: 0

Verdict: FAIL, 0 cells pass. BTC Monday +0.71% (t 3.3) and BTC turn-of-month +3.0%/window (t 3.5) were 2015-20 only (2021-26 t 1.2 / 0.0).
Closest: ETH turn of month +1.3 / +1.2% per window (t 1.8 / 1.3) - below t 2 and half eaten by the 0.40% round trip. Closed.
