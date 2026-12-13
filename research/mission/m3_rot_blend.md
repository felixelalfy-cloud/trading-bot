# ROT lookback blend (13 Dec 2026)

ROT lookback blend (13 Dec 2026, worker): live ROT = best of TLT/IAU by 126-day return if > 0 (50%). Blend = average of the
63/126/252-day returns (less dependence on one lookback). Monthly at the last trading day's close, cost 3 bp/side.
Measured alone and next to MRD (1/3 each QQQ/SMH/XLK). Halves 2006-15 / 2016-26. Change only if +0.05 Sharpe in both.

| variant          |   rot_sharpe_06-15 |   rot_pct_06-15 |   core_sharpe_06-15 |   core_pct_06-15 |   rot_sharpe_16-26 |   rot_pct_16-26 |   core_sharpe_16-26 |   core_pct_16-26 |
|:-----------------|-------------------:|----------------:|--------------------:|-----------------:|-------------------:|----------------:|--------------------:|-----------------:|
| live 126         |               0.66 |             5.5 |                0.98 |             14.2 |               0.47 |             3.6 |                1.45 |             26   |
| blend 63/126/252 |               0.61 |             5.3 |                0.95 |             14   |               0.39 |             3   |                1.41 |             25.4 |
| 63               |               0.52 |             4.3 |                0.89 |             13   |               0.55 |             4.1 |                1.5  |             26.5 |
| 252              |               0.59 |             5.5 |                0.93 |             14.2 |               0.52 |             4.1 |                1.46 |             26.5 |
