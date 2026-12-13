# Earnings repeat (prior surprise -> next gap) 13 Dec 2026

Earnings repeat: does LAST quarter's surprise predict the NEXT announcement's gap? (13 Dec 2026, worker)
Bernard-Thomas: part of PEAD lands at the next announcement. Trade idea: hold over the next report when the prior
surprise was big. Outcome = next event's reaction gap (%, raw; gap column of the event files).
Groups fixed in advance: prior surprise quintiles by period. Sets: live 107 (pead_events.csv), unseen wide (pead_events_wide.csv),
mid caps (pead_events_mid.csv). Halves 2004-14 / 2015-26. Pass = top-minus-all t >= 2 in both halves on live AND unseen.

| set     | period   |     n |   all_gap |   top_gap |   bot_gap |   t_top_vs_all |   t_clustered |   top_hit |
|:--------|:---------|------:|----------:|----------:|----------:|---------------:|--------------:|----------:|
| live107 | 2004-14  |  4235 |      0.4  |      0.29 |      0.7  |          -0.61 |         -0.35 |      0.54 |
| live107 | 2015-26  |  5035 |      0.17 |      0.05 |      0.39 |          -0.72 |          0.01 |      0.51 |
| wide    | 2004-14  |  8345 |      0.28 |      0.42 |      0.34 |           1.2  |          1.06 |      0.55 |
| wide    | 2015-26  | 11031 |      0.09 |      0.21 |      0.17 |           0.86 |          1.06 |      0.52 |
| mid     | 2004-14  | 10607 |      0.28 |      0.37 |      0.18 |           0.87 |          0.59 |      0.54 |
| mid     | 2015-26  | 16764 |      0.37 |      0.58 |      0.6  |           1.9  |          1.74 |      0.56 |
