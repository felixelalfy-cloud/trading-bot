# PEAD capacity sim with point-in-time baselines (13 Dec 2026, run G)

raw = sum w*x40 per year (% of account, vs SPY); pit_edge = sum w*(x40 - same-stock baseline in the same S&P-membership state) = survivorship removed.

| variant                    | per   |   trades_yr |   raw_pct_yr |   pit_edge_pct_yr |   wide_share |
|:---------------------------|:------|------------:|-------------:|------------------:|-------------:|
| pead only (107)            | 04-12 |        14.8 |         3.52 |             -0.57 |            0 |
| pead only (107)            | 13-19 |        16   |         5.75 |              2.44 |            0 |
| pead only (107)            | 20-26 |        15   |         3.07 |              1.23 |            0 |
| pead + peadw (live config) | 04-12 |        22.4 |         3.71 |             -1.51 |           64 |
| pead + peadw (live config) | 13-19 |        22.1 |         7.29 |              2.69 |           42 |
| pead + peadw (live config) | 20-26 |        20.1 |         2.63 |              0.4  |           45 |
| pead + peadw max 2 slots   | 04-12 |        20.4 |         5.21 |              0.1  |           43 |
| pead + peadw max 2 slots   | 13-19 |        20.6 |         7.58 |              3.55 |           33 |
| pead + peadw max 2 slots   | 20-26 |        18.7 |         1.49 |             -0.71 |           34 |
