  rows.append(dict(rule=nm, period=per, **stats(x.loc[a:b]), excess_yr=round(ex.mean()*252*100, 1), excess_t=round(ex.mean()/ex.std()*np.sqrt(len(ex)), 2)))
| rule       | period   |   cagr |   sharpe |   maxdd |    t |   excess_yr |   excess_t |
|:-----------|:---------|-------:|---------:|--------:|-----:|------------:|-----------:|
| top3 12-1m | 2005-15  |    6.6 |     0.4  |   -41.6 | 1.33 |         0.5 |       0.09 |
| top3 12-1m | 2016-26  |    8.2 |     0.49 |   -37.7 | 1.62 |        -1.1 |      -0.29 |
| top3 6m    | 2005-15  |    7.5 |     0.45 |   -36   | 1.49 |         1.2 |       0.2  |
| top3 6m    | 2016-26  |    6.3 |     0.4  |   -49.1 | 1.34 |        -2.9 |      -0.79 |
| top3 3m    | 2005-15  |   11.1 |     0.6  |   -35.9 | 2    |         4.5 |       0.79 |
| top3 3m    | 2016-26  |    7.4 |     0.48 |   -35.5 | 1.57 |        -2.2 |      -0.5  |
| EW all 16  | 2005-15  |    5.4 |     0.33 |   -60.7 | 1.11 |         0   |     nan    |
| EW all 16  | 2016-26  |    9.8 |     0.61 |   -37.6 | 2    |         0   |     nan    |

Verdict (12 Dec 2026, worker): FAIL. Country momentum top-3 never beats equal weight significantly (excess t -0.79..0.79); Sharpe 0.40-0.60, DD -36..-49%.
