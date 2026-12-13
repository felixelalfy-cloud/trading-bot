# PEAD near vs far from the 52-week high (13 Dec 2026)

PEAD x 52-week high (13 Dec 2026, worker). Pre-registered: live-rule events (gap>=5, held, surprise>0) split by
reaction-day close / max close of the prior 252 days: NEAR (>= 0.95, incl. new highs) vs FAR (< 0.95).
Idea (George-Hwang + anchoring): good news near the 52w high is under-reacted more. Three event sets:
live 107 (pead_events.csv), unseen 246 large (pead_events_wide.csv), mid caps 394 (pead_events_mid.csv). 40d excess vs SPY.

| set     | period   |   n_near |   near |   n_far |   far |   diff_t |
|:--------|:---------|---------:|-------:|--------:|------:|---------:|
| live107 | 2004-12  |       57 |   2.8  |      89 |  2.68 |     0.06 |
| live107 | 2013-19  |       93 |   2.92 |      40 |  3.89 |    -0.47 |
| live107 | 2020-26  |       78 |   3.03 |      55 |  1.93 |     0.55 |
| wide246 | 2004-12  |      169 |   2.69 |     197 |  2.03 |     0.56 |
| wide246 | 2013-19  |      170 |   0.37 |      91 |  2.21 |    -1.48 |
| wide246 | 2020-26  |      178 |   0.56 |     187 |  0.3  |     0.19 |
| mid394  | 2004-12  |      188 |   0.09 |     262 |  3.28 |    -2.22 |
| mid394  | 2013-19  |      238 |   0.58 |     179 |  1.7  |    -0.88 |
| mid394  | 2020-26  |      341 |  -1.32 |     332 |  1.45 |    -2.22 |
