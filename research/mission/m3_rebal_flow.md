| variant                 | period   |   cagr |   sharpe |   t_daily |   events |   mean_bp |   t_events |    dd |
|:------------------------|:---------|-------:|---------:|----------:|---------:|----------:|-----------:|------:|
| long SPY if spread<0    | 2005-15  |    4.3 |     0.57 |      1.88 |       89 |        56 |       1.84 | -10.4 |
| long SPY if spread<0    | 2016-26  |    4.7 |     0.83 |      2.75 |       78 |        67 |       3.35 |  -7.3 |
| long QQQ if spread<0    | 2005-15  |    2.8 |     0.37 |      1.24 |       89 |        38 |       1.29 | -13.6 |
| long QQQ if spread<0    | 2016-26  |    4.8 |     0.65 |      2.16 |       78 |        70 |       2.71 |  -9.6 |
| L/S SPY-TLT by -spread  | 2005-15  |    5.7 |     0.48 |      1.58 |      132 |        54 |       1.87 | -19.8 |
| L/S SPY-TLT by -spread  | 2016-26  |    5.6 |     0.56 |      1.85 |      132 |        49 |       2.03 | -15.5 |
| always long SPY last 5d | 2005-15  |    2.8 |     0.33 |      1.11 |      132 |        26 |       1.19 | -19.3 |
| always long SPY last 5d | 2016-26  |    3.8 |     0.5  |      1.67 |      132 |        34 |       1.77 | -13.5 |
|   days | period   |   sharpe |   ev_bp |   all_bp |   n |
|-------:|:---------|---------:|--------:|---------:|----:|
|      3 | 05-15    |     0.44 |      28 |       17 |  97 |
|      3 | 16-26    |     0.47 |      33 |       16 |  72 |
|      4 | 05-15    |     0.77 |      71 |       41 |  87 |
|      4 | 16-26    |     0.56 |      45 |       32 |  71 |
|      5 | 05-15    |     0.57 |      56 |       32 |  89 |
|      5 | 16-26    |     0.83 |      67 |       40 |  78 |
|      6 | 05-15    |     0.4  |      46 |       21 |  82 |
|      6 | 16-26    |     0.75 |      76 |       37 |  74 |
|      7 | 05-15    |     0.27 |      36 |       11 |  76 |
|      7 | 16-26    |     0.62 |      64 |       41 |  76 |
|      8 | 05-15    |     0.28 |      40 |       16 |  77 |
|      8 | 16-26    |     0.66 |      77 |       38 |  71 |

(table 2: entry k days before month end; ev_bp = mean per active month when spread<0, all_bp = always-long mean per month)

Verdict (12 Dec 2026, worker): WEAK - not added. Long SPY for the last 5 days only when stocks lagged bonds month-to-date:
2005-15 Sharpe 0.57 (t 1.88), 2016-26 0.83 (t 2.75); fails the 0.8 bar on the older period. Sign is consistent: in all 12
(entry day x period) cells the conditional months beat the unconditional last-days return by ~+10..+35 bp. A real but small flow effect
(~4%/yr at ~15% exposure). Possible later use: small idle-capital sleeve next to MRD; test the combo before any paper use.
