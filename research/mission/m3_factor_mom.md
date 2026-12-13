# Time-series factor momentum (13 Dec 2026)

Time-series factor momentum (Ehsani-Linnainmaa 2019; Gupta-Kelly 2019) - 13 Dec 2026, worker.
Ken French daily factors (SMB HML RMW CMA MOM; data to Oct 2026, fetched from mba.tuck.dartmouth.edu).
Rule: each month hold each factor (equal weight) only if its prior 12-month return > 0, else 0. Compare to always-on.
Pre-registered periods: 1975-2004 / 2005-15 / 2016-26 (published 2019 -> 2020-26 is post-publication).
Then: tradable ETF version 2014-26: 'factor ETFs' MTUM/QUAL/USMV/VLUE/IJR minus SPY (long-only tilt, 12m rule).

| rule                  | period    |   ret_yr |   sharpe |    t |   diff_vs_always |   diff_t |
|:----------------------|:----------|---------:|---------:|-----:|-----------------:|---------:|
| TS factor mom (12m>0) | 1975-2004 |     4.94 |     0.96 | 5.25 |            -0.67 |    -1.24 |
| always-on 5 factors   | 1975-2004 |     5.61 |     1.08 | 5.91 |           nan    |   nan    |
| TS factor mom (12m>0) | 2005-15   |     1.2  |     0.33 | 1.1  |            -0.19 |    -0.28 |
| always-on 5 factors   | 2005-15   |     1.39 |     0.37 | 1.23 |           nan    |   nan    |
| TS factor mom (12m>0) | 2016-26   |     1.09 |     0.24 | 0.8  |             0.76 |     0.76 |
| always-on 5 factors   | 2016-26   |     0.33 |     0.07 | 0.22 |           nan    |   nan    |
| TS factor mom (12m>0) | 2020-26   |     2.23 |     0.44 | 1.15 |             1.22 |     0.85 |
| always-on 5 factors   | 2020-26   |     1.01 |     0.17 | 0.44 |           nan    |   nan    |

| rule                    | period   |   ret_yr |   sharpe |     t |
|:------------------------|:---------|---------:|---------:|------:|
| ETF tilt vs SPY (12m>0) | 2014-19  |    -0.52 |    -0.27 | -0.65 |
| ETF all-on vs SPY       | 2014-19  |    -0.18 |    -0.08 | -0.2  |
| ETF tilt vs SPY (12m>0) | 2020-26  |    -0.53 |    -0.16 | -0.41 |
| ETF all-on vs SPY       | 2020-26  |    -1.92 |    -0.38 | -1.01 |
