# 1.9x gross cap: cost and who pays (13 Dec 2026)

P&L of the LIVE engine code's holdings 2023-2026 (from m4_replay.py + m4_replay_pead.py) (13 Dec 2026, worker).
Weights as live: mrd 1/3 each, rot 0.5, tme 0.5, auct -0.5 (SPTL), PEAD 10% strong / 5% weak. Position after day D's
close earns D -> D+1 (dividend-adjusted closes). Cost 3 bp per side on every weight change. No gross cap applied (reported).
This is 'what the paper account would have made with today's code', an in-sample yardstick for M4 (rules were fit partly on it).

| variant                    |   cagr |   sharpe |   maxdd |   mrd_pct_yr |   pead_pct_yr |   rot_pct_yr |   tme_pct_yr |   auct_pct_yr |   mrd_trimmed_days |
|:---------------------------|-------:|---------:|--------:|-------------:|--------------:|-------------:|-------------:|--------------:|-------------------:|
| no cap                     |   48.5 |     1.71 |   -23.4 |        20.75 |         10.52 |         8.85 |         0.9  |          1.64 |                  0 |
| live: cap 1.9              |   40.9 |     1.57 |   -23.2 |        15.43 |         10.65 |         8.85 |         0.66 |          1.5  |                122 |
| cap 1.9, tme+auct 0.35     |   42.2 |     1.6  |   -22.6 |        16.76 |         10.65 |         8.85 |         0.58 |          1.22 |                116 |
| cap 1.9, rot+tme+auct 0.35 |   42.4 |     1.65 |   -22.5 |        19.1  |         10.95 |         6.19 |         0.62 |          1.08 |                 36 |
| cap 1.9, pead 7%/3.5%      |   40.1 |     1.58 |   -22.4 |        18.16 |          7.45 |         8.85 |         0.65 |          1.25 |                 59 |
| cap 1.9 + MRD reserve 0.67 |   40.3 |     1.54 |   -23.1 |        16.51 |         10.33 |         8.85 |         0.17 |          0.78 |                101 |
| cap 1.9 + MRD reserve 1.0  |   43.5 |     1.6  |   -22.7 |        20.75 |          9.38 |         8.85 |        -0.29 |          0.38 |                  0 |
