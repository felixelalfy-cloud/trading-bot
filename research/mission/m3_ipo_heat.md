# IPO market heat -> future index returns (17 Dec 2026, run N)

17 Dec 2026 (worker, run N): IPO market heat as sentiment (Baker-Wurgler use IPO counts / first-day returns). Monthly count of
operating-company IPOs >= $100M (ipo_priced.csv, SPACs removed as in m3_ipo_lockup) -> trailing 3-month count, z vs trailing 36 months.
Next 3-month and 12-month QQQ/SPY return regressed on it (non-overlapping 3-month steps for the 3m test). 2010-26 only (few cycles).

| asset   |   horizon_m |   n |   slope_pct_per_sd |     t |   hot_z_gt1 |   cold_z_lt_m1 |
|:--------|------------:|----:|-------------------:|------:|------------:|---------------:|
| SPY     |           3 |  61 |              -0.09 | -0.15 |         2.7 |            2.5 |
| SPY     |          12 |  15 |              -1.58 | -0.83 |        13.8 |           19.1 |
| QQQ     |           3 |  61 |              -0.3  | -0.41 |         3.4 |            4.1 |
| QQQ     |          12 |  15 |              -1.77 | -0.67 |        19.5 |           20.5 |

Verdict: FAIL. Right sign (hot IPO market -> lower returns) but tiny and insignificant (t -0.2..-0.8; only 15 non-overlapping years).
