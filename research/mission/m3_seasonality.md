# Same-calendar-month seasonality across 30 ETFs (13 Dec 2026)

Return seasonality across assets (Keloharju-Linnainmaa-Nyberg 2016) - 13 Dec 2026, worker.
Universe fixed in advance: 18 country ETFs (1996+), 9 sector SPDRs (1999+), TLT/IEF (2002+), GLD (2004+).
Each month-end: signal = mean return of the SAME calendar month over all prior years (min 5 years history).
Long top 3 (and top 5), equal weight, vs equal-weight all available. Cost 0.05%/side on turnover.
Also long-short top5-bottom5 (gross, info only). Pass = Sharpe >= 0.8 and excess t >= 2 in both halves.

| rule          | period   |   n |   ret_yr |   sharpe |     t |   excess_yr |   excess_t |
|:--------------|:---------|----:|---------:|---------:|------:|------------:|-----------:|
| top3          | 2002-13  | 144 |      8.2 |     0.44 |  1.51 |        -3   |      -1.17 |
| top3          | 2014-26  | 156 |      6.2 |     0.39 |  1.39 |        -2   |      -0.78 |
| top5          | 2002-13  | 144 |      9.1 |     0.5  |  1.73 |        -2.2 |      -1.19 |
| top5          | 2014-26  | 156 |      6.9 |     0.47 |  1.69 |        -1.3 |      -0.69 |
| LS 5-5 (info) | 2002-13  | 144 |     -2   |    -0.16 | -0.57 |        -2   |      -0.57 |
| LS 5-5 (info) | 2014-26  | 156 |     -1.9 |    -0.16 | -0.59 |        -1.9 |      -0.59 |
| EW all        | 2002-13  | 144 |     11.3 |     0.65 |  2.26 |       nan   |     nan    |
| EW all        | 2014-26  | 156 |      8.2 |     0.61 |  2.21 |       nan   |     nan    |
