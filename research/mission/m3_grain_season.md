# Grain harvest seasonality (17 Dec 2026, run N)

17 Dec 2026 (worker, run N): grain 'weather premium' seasonality (pre-registered): corn and wheat prices tend to carry a risk premium
into early summer and fall into harvest. Short CORN / WEAT (Teucrium ETFs, roll costs included) from the last trading day of June to
the last trading day of September; compare with the same 3-month return in other years' other quarters. Also soybeans (SOYB).
Data 2011-2026 (ETF life). Pass = window mean < 0 in both 2011-18 and 2019-26 with a hit rate >= 70% and Sharpe of the short >= 0.8.

| etf   | period   |   n |   jul_sep_pct |   hit_down |   other_q_pct | years                                                                     |
|:------|:---------|----:|--------------:|-----------:|--------------:|:--------------------------------------------------------------------------|
| CORN  | 2011-18  |   8 |          -6.4 |       0.88 |          -1   | 2011:-2, 2012:+15, 2013:-13, 2014:-23, 2015:-9, 2016:-9, 2017:-7, 2018:-3 |
| CORN  | 2019-26  |   8 |           1.5 |       0.5  |           0.2 | 2019:-8, 2020:+6, 2021:-6, 2022:+7, 2023:-1, 2024:+1, 2025:-1, 2026:+14   |
| SOYB  | 2011-18  |   7 |          -5.6 |       0.71 |           0.8 | 2012:+9, 2013:-2, 2014:-20, 2015:-12, 2016:-13, 2017:+2, 2018:-2          |
| SOYB  | 2019-26  |   8 |           1.2 |       0.75 |           2   | 2019:-1, 2020:+13, 2021:-7, 2022:-4, 2023:-1, 2024:-3, 2025:-1, 2026:+13  |
| WEAT  | 2011-18  |   7 |          -8.8 |       0.86 |          -2.5 | 2012:+11, 2013:-2, 2014:-21, 2015:-18, 2016:-13, 2017:-16, 2018:-2        |
| WEAT  | 2019-26  |   8 |           0.1 |       0.5  |          -0.9 | 2019:-8, 2020:+13, 2021:+5, 2022:+1, 2023:-14, 2024:-1, 2025:-7, 2026:+12 |

Verdict: FAIL. Strong in 2011-18 (Jul-Sep -6..-9%, 71-88% down), gone in 2019-26 (+0..+1.5%, 50-75% down; 2020 and 2026 +6..+14%).
