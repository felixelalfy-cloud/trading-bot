# Month-end window in HY/EM/muni bond ETFs (13 Dec 2026)

Month-end window (last 3 trading days) in high-yield / EM / muni bond ETFs (13 Dec 2026, worker).
HYG JNK EMB MUB BKLN vs other days; halves 2008-16 / 2017-26. As add-on: is it > the +0.05 Sharpe rule? Only checked if both halves t >= 2.

| sym   | period   |   win_bp |   other_bp |    t |   corr_with_VGLT_window |
|:------|:---------|---------:|-----------:|-----:|------------------------:|
| HYG   | 2008-16  |      8.5 |        1.5 | 1.36 |                   -0.35 |
| HYG   | 2017-26  |      4.1 |        1.3 | 1.14 |                    0.2  |
| JNK   | 2008-16  |      9.6 |        1.3 | 1.82 |                   -0.35 |
| JNK   | 2017-26  |      4.1 |        1.3 | 1.12 |                    0.19 |
| EMB   | 2008-16  |     13.3 |        0.8 | 2.91 |                   -0.06 |
| EMB   | 2017-26  |      3.8 |        0.9 | 1.02 |                    0.38 |
| MUB   | 2008-16  |      2   |        1.5 | 0.3  |                    0.26 |
| MUB   | 2017-26  |      2.6 |        0.5 | 1.62 |                    0.49 |
| BKLN  | 2008-16  |      4.4 |        0.7 | 2.16 |                   -0.32 |
| BKLN  | 2017-26  |      2.5 |        1.6 | 0.53 |                   -0.06 |
| VGLT  | 2008-16  |     13.2 |        1.3 | 2.25 |                    1    |
| VGLT  | 2017-26  |     10.2 |       -1.4 | 2.66 |                    1    |
