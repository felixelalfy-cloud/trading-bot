# PEAD: Yahoo vs Nasdaq EPS surprise agreement (17 Dec 2026, run N)

17 Dec 2026 (worker, run N): how often do Yahoo (engine source) and Nasdaq (earn_fetch.py) agree on the EPS surprise for the live
PEAD names? Yahoo: yfinance get_earnings_dates(limit=40) per name (~10 years). Nasdaq: /tmp/claude-0/earn history. Match on date
(+-1 day). Report: sign agreement, 'strong' (>= 10%) agreement, and how many live-rule decisions (surprise > 0) would flip.

|   yahoo_rows |   matched | years     |   sign_agree |   strong_agree |   beat_flip_share |   corr |   median_abs_diff_pp |
|-------------:|----------:|:----------|-------------:|---------------:|------------------:|-------:|---------------------:|
|         5188 |      4815 | 2014-2026 |        0.941 |          0.926 |             0.059 |   0.38 |                 0.97 |

Latest sign disagreements:

| sym   | d                   |      y |      n |   y_eps | n_eps   |
|:------|:--------------------|-------:|-------:|--------:|:--------|
| ADBE  | 2026-03-12 00:00:00 |   3.18 |  -0.41 |    6.06 | $4.83   |
| TSLA  | 2026-04-22 00:00:00 |  17.15 | -14.29 |    0.41 | $0.18   |
| NOW   | 2026-04-22 00:00:00 |   0.36 | -10.91 |    0.97 | $0.49   |
| ABBV  | 2026-04-29 00:00:00 |  -0.77 |   1.15 |    2.65 | $2.65   |
| AMZN  | 2026-04-29 00:00:00 |  68.18 |  -2.5  |    2.78 | $1.56   |
| ADBE  | 2026-06-11 00:00:00 |   2.5  |  -3.38 |    5.96 | $4.58   |
| PEP   | 2026-07-09 00:00:00 |  -0.37 |   0.46 |    2.2  | $2.20   |
| NOW   | 2026-07-22 00:00:00 |   5.05 | -22.5  |    0.9  | $0.31   |
| KMB   | 2026-08-04 00:00:00 |   5.68 | -10    |    2.12 | $1.80   |
| ADBE  | 2026-09-10 00:00:00 |   0.71 |  -2.26 |    6.13 | $4.75   |
| META  | 2026-10-21 00:00:00 | -29.33 |  13.5  |    3.83 | $7.40   |
| ABT   | 2026-10-21 00:00:00 |   0.03 |  -0.7  |    1.42 | $1.42   |
| TSLA  | 2026-10-21 00:00:00 |   6.4  |  -9.09 |    0.48 | $0.20   |
| QCOM  | 2026-11-04 00:00:00 |   0.48 |  -0.68 |    2.17 | $1.45   |
| SPG   | 2026-11-05 00:00:00 |  19.27 | -53.61 |    1.94 | $3.37   |

Verdict: 4,815 matched releases (2014-26). Surprise SIGN agrees 94.1%, 'strong' (>= 10%) class agrees 92.6%; correlation only 0.38 because
Nasdaq often uses GAAP EPS (AMZN 1.56 vs adjusted 2.78, META, NOW, TSLA). Yahoo = analyst-adjusted EPS = the right input for PEAD -> keep
Yahoo as the engine source; Nasdaq only as a cross-check (it explains the LEN disagreement). The broad tests on Nasdaq data (m3_sue_broad,
m3_pead_broad) carry ~6% label noise - small next to their effects.
