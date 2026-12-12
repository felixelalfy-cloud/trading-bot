| rule                      |   mnq | period   |   attempts |   pass_pct |   fail_pct |   timeout_pct |
|:--------------------------|------:|:---------|-----------:|-----------:|-----------:|--------------:|
| MRD next-day long         |     3 | 2010-15  |       1510 |        0   |        0.7 |          99.3 |
| MRD next-day long         |     3 | 2016-26  |       2742 |        1   |       24.7 |          74.3 |
| MRD next-day long         |     5 | 2010-15  |       1510 |        0   |        2.3 |          97.7 |
| MRD next-day long         |     5 | 2016-26  |       2742 |        2   |       40.2 |          57.9 |
| MRD next-day long         |     8 | 2010-15  |       1510 |        0   |        8.1 |          91.9 |
| MRD next-day long         |     8 | 2016-26  |       2742 |        1.7 |       54.4 |          43.9 |
| long every day (baseline) |     3 | 2010-15  |       1510 |        0   |        0.9 |          99.1 |
| long every day (baseline) |     3 | 2016-26  |       2742 |        9   |       47.3 |          43.7 |
| long every day (baseline) |     5 | 2010-15  |       1510 |        0   |        7   |          93   |
| long every day (baseline) |     5 | 2016-26  |       2742 |        9.4 |       62.8 |          27.8 |
| long every day (baseline) |     8 | 2010-15  |       1510 |        0.6 |       22.7 |          76.7 |
| long every day (baseline) |     8 | 2016-26  |       2742 |        6.9 |       76.4 |          16.7 |

Verdict (12 Dec 2026, worker): FAIL for evals. Evals force flat by 15:55, so MRD loses its overnight half; the next-day-only version
passes a 10-day 50K eval in only 1-2% of attempts (2016-26), worse than blindly going long every day (7-9%), because it trades just
2-4 days per window. (2010-15 rows: QQQ price was low, so 3-8 MNQ were tiny positions -> nearly all timeouts.)
=> No future eval based on MRD. Combined with TREND1030 (~30% pass over 30 days, far less over 10): do not buy another eval.
