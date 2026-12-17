# Vol-managed equity outside the test data (17 Dec 2026, run M)

T-bills) real outside the data it was picked on? Ken French daily market excess returns (data_kf/): US 1927-1998 (never used: option D
was tested 2005-26), Europe / Japan / Asia-Pacific ex Japan 1990-2026 (never used). Compare with buy & hold excess return, no costs
(monthly, ~0.5 orders). Pass = higher Sharpe than buy & hold in each block, and max DD smaller.

| market   | period    |   bh_sharpe |   vm_sharpe |   bh_dd |   vm_dd |   bh_excess_pct |   vm_excess_pct |   avg_w | pass   |
|:---------|:----------|------------:|------------:|--------:|--------:|----------------:|----------------:|--------:|:-------|
| US       | 1927-62   |        0.45 |        0.56 |   -84.9 |   -68.8 |             8.4 |             7.3 |    0.89 | True   |
| US       | 1963-98   |        0.5  |        0.48 |   -56.2 |   -50.9 |             6.5 |             5.9 |    0.96 | False  |
| Europe   | 1990-2007 |        0.47 |        0.48 |   -53.8 |   -49.9 |             7.2 |             6.4 |    0.93 | True   |
| Europe   | 2008-26   |        0.26 |        0.24 |   -60.7 |   -44.4 |             5.2 |             3.5 |    0.86 | False  |
| Japan    | 1990-2007 |       -0.06 |       -0.13 |   -74   |   -69   |            -1.2 |            -2.2 |    0.77 | False  |
| Japan    | 2008-26   |        0.31 |        0.3  |   -45.8 |   -32.6 |             6.5 |             4.8 |    0.84 | False  |
| AsiaPac  | 1990-2007 |        0.61 |        0.66 |   -53.1 |   -47.8 |             9.4 |             9   |    0.93 | True   |
| AsiaPac  | 2008-26   |        0.25 |        0.24 |   -60.7 |   -46   |             4.2 |             3.3 |    0.92 | False  |


## target 10%

| market   | period    |   bh_sharpe |   vm_sharpe |   bh_dd |   vm_dd |   bh_excess_pct |   vm_excess_pct |   avg_w | pass   |
|:---------|:----------|------------:|------------:|--------:|--------:|----------------:|----------------:|--------:|:-------|
| US       | 1927-62   |        0.45 |        0.63 |   -84.9 |   -53   |             8.4 |             6.8 |    0.78 | True   |
| US       | 1963-98   |        0.5  |        0.49 |   -56.2 |   -43.2 |             6.5 |             5   |    0.86 | False  |
| Europe   | 1990-2007 |        0.47 |        0.56 |   -53.8 |   -39.3 |             7.2 |             6.1 |    0.78 | True   |
| Europe   | 2008-26   |        0.26 |        0.2  |   -60.7 |   -33.7 |             5.2 |             2.3 |    0.69 | False  |
| Japan    | 1990-2007 |       -0.06 |       -0.15 |   -74   |   -55.9 |            -1.2 |            -1.7 |    0.55 | False  |
| Japan    | 2008-26   |        0.31 |        0.3  |   -45.8 |   -25.2 |             6.5 |             3.5 |    0.62 | False  |
| AsiaPac  | 1990-2007 |        0.61 |        0.72 |   -53.1 |   -43.2 |             9.4 |             8.1 |    0.78 | True   |
| AsiaPac  | 2008-26   |        0.25 |        0.17 |   -60.7 |   -34   |             4.2 |             1.9 |    0.77 | False  |
