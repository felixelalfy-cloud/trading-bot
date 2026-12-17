# Surprise drift by analyst coverage (17 Dec 2026, run N)

17 Dec 2026 (worker, run N): earnings-surprise drift by analyst coverage (Hong-Lim-Stein: news travels slowly in neglected stocks).
Same data/universe/entry as m3_sue_broad.py, but split BEAT-MISS by # estimates: 5-7 (low), 8-14, >= 15 (high). Also gap-like proxy:
BEAT with day-after move >= +5%. 60-day excess vs SPY, 0.20% round trip, t clustered by month.

| period   | coverage   |     n |   beat_minus_miss_pct |   bm_t |   beat_and_up5_n |   beat_up5_net_pct |   bu_t |
|:---------|:-----------|------:|----------------------:|-------:|-----------------:|-------------------:|-------:|
| 2011-18  | low 5-7    |  6151 |                  0.29 |   0.26 |             1004 |              -0.55 |   0.28 |
| 2011-18  | mid 8-14   |  9955 |                  0.54 |   0.6  |             1577 |               0.52 |   0.95 |
| 2011-18  | high 15+   |  2704 |                 -0.53 |  -0.32 |              432 |               0.24 |   0.39 |
| 2019-26  | low 5-7    | 14279 |                  1.34 |   1.48 |             2732 |              -1.04 |  -1.74 |
| 2019-26  | mid 8-14   |  9555 |                  1.23 |   0.64 |             1810 |              -0.82 |  -1.32 |
| 2019-26  | high 15+   |   520 |                  6.04 |   1.08 |              103 |              -0.1  |   0.2  |

Verdict: FAIL. No coverage group shows a reliable drift: beat-minus-miss t <= 1.5 everywhere; 'beat + up 5%' (PEAD-like) is negative in
low/mid coverage since 2019 (-1.0 / -0.8%, t -1.7 / -1.3). Neglected-stock drift is not there in this liquid universe.
