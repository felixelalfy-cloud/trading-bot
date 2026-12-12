benchmark: SPY if in the price file, else QQQ (files were downloaded with QQQ only)

| universe   | period   |   events |   mean_pct |   base_pct |   q_t |   hit |
|:-----------|:---------|---------:|-----------:|-----------:|------:|------:|
| live107    | 2004-12  |     3460 |       0.13 |       0.07 |  1.28 |    52 |
| live107    | 2013-19  |     2912 |      -0.32 |      -0.01 | -4.25 |    44 |
| live107    | 2020-26  |     2957 |       0.07 |      -0.03 |  0.51 |    49 |
| unseen     | 2004-12  |     6808 |       0.14 |       0.11 |  1.11 |    50 |
| unseen     | 2013-19  |     6112 |      -0.21 |       0    | -2.02 |    45 |
| unseen     | 2020-26  |     6653 |       0.08 |      -0.04 |  0.49 |    49 |

Verdict (12 Dec 2026, worker): FAIL. Pre-earnings run-up (vs QQQ, after 0.10%) is ~0 and even negative in 2013-19 (-0.2..-0.3%, t -2..-4.3). No sleeve.
