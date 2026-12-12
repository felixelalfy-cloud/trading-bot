# FINRA daily short-sale volume as a signal (12 Dec 2026, worker) - FAIL

Data: FINRA Reg SHO consolidated daily files (cdn.finra.org, Aug 2018+; older per-venue files not used), 425 large caps + ETFs; rebuild with finra_shvol_fetch.py (~1 min).

| test                                          | per     |   weeks |   mean_bp |     t |   rank_ic |   ic_t |
|:----------------------------------------------|:--------|--------:|----------:|------:|----------:|-------:|
| A low-z minus high-z quintile, next week      | 2019-22 |     183 |      15.2 |  2.32 |    -0.004 |  -0.74 |
| A low-z minus high-z quintile, next week      | 2023-26 |     198 |       3   |  0.45 |    -0.012 |  -2.69 |
| B MRD QQQ: next day if short-vol z > 1 vs not | 2019-22 |      38 |      18   |  0.86 |   nan     | nan    |
| B MRD QQQ: next day if short-vol z > 1 vs not | 2023-26 |      35 |     -20.7 | -0.84 |   nan     | nan    |
| B MRD SMH: next day if short-vol z > 1 vs not | 2019-22 |      44 |     -32.6 | -0.78 |   nan     | nan    |
| B MRD SMH: next day if short-vol z > 1 vs not | 2023-26 |      39 |      20.4 |  0.32 |   nan     | nan    |
| B MRD XLK: next day if short-vol z > 1 vs not | 2019-22 |      39 |       7.6 |  0.28 |   nan     | nan    |
| B MRD XLK: next day if short-vol z > 1 vs not | 2023-26 |      51 |     -12   | -0.59 |   nan     | nan    |

Verdict: A) more shorting -> slightly lower next-week returns (rank IC negative in both periods, t -0.7 / -2.7), but the tradable quintile spread fell from +15 bp/week (t 2.3, 2019-22) to +3 bp (t 0.45, 2023-26), below the cost of weekly rebalancing (~10+ bp). B) short volume does not change the MRD bounce (signs flip). FAIL; data source noted.
