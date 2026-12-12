# PEAD beat-streak filter (fixed in advance; 13 Dec 2026, worker)

x40 = 40d excess vs SPY (%). all-row t = quarter-clustered.

| set       | filter    | per   |   n_in |   in_mean |   n_out |   out_mean |   diff_t |
|:----------|:----------|:------|-------:|----------:|--------:|-----------:|---------:|
| live107   | prev_beat | 04-12 |    137 |      3.51 |      31 |       1.54 |     0.96 |
| live107   | prev_beat | 13-19 |    110 |      3.35 |      24 |       2.66 |     0.28 |
| live107   | prev_beat | 20-26 |    110 |      1.74 |      23 |       6.58 |    -1.47 |
| live107   | prev_beat | all   |    357 |      2.91 |      78 |       3.37 |    -0.11 |
| live107   | prev_trig | 04-12 |     24 |      4    |     144 |       3    |     0.43 |
| live107   | prev_trig | 13-19 |     12 |      9.35 |     122 |       2.63 |     1.1  |
| live107   | prev_trig | 20-26 |     11 |      3.6  |     122 |       2.48 |     0.26 |
| live107   | prev_trig | all   |     47 |      5.27 |     388 |       2.72 |     1.76 |
| unseen239 | prev_beat | 04-12 |    287 |      2.07 |      98 |       4.09 |    -1.3  |
| unseen239 | prev_beat | 13-19 |    205 |      0.83 |      61 |       1.21 |    -0.29 |
| unseen239 | prev_beat | 20-26 |    308 |      0.57 |      59 |      -0.11 |     0.37 |
| unseen239 | prev_beat | all   |    800 |      1.18 |     218 |       2.14 |    -0.09 |
| unseen239 | prev_trig | 04-12 |     48 |     -0.07 |     337 |       2.96 |    -1.56 |
| unseen239 | prev_trig | 13-19 |     33 |      0.94 |     233 |       0.92 |     0.01 |
| unseen239 | prev_trig | 20-26 |     44 |      2.36 |     323 |       0.2  |     0.85 |
| unseen239 | prev_trig | all   |    125 |      1.05 |     893 |       1.43 |    -0.41 |
