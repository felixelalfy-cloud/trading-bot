# UNG on gas-storage report days (17 Dec 2026, run N)

17 Dec 2026 (worker, run N): re-check of the WATCH item 'short UNG on gas-storage-report day' with release DATES from the Nasdaq
economic calendar (econ_us.csv 'Natural Gas Storage'; holiday weeks move the day). Report-day UNG return (close d-1 -> close d) vs
all other days; short sleeve = short from the close before to the close of the report day, 0.03%/side. Periods 2011-18 / 2019-26 / 2023-26.
Note: calendar coverage thins after 2018 -> also the plain-Thursday version for comparison.

| version        | period   |   n |   day_bp |   other_bp |   diff_t |   short_sleeve_sharpe |
|:---------------|:---------|----:|---------:|-----------:|---------:|----------------------:|
| calendar dates | 2011-18  | 239 |     -0.5 |       -8   |     0.5  |                 -0.14 |
| calendar dates | 2019-26  |  67 |     -5.6 |       -4.3 |    -0.03 |                 -0    |
| calendar dates | 2023-26  |  24 |      2.5 |       -9.9 |     0.19 |                 -0.07 |
| every Thursday | 2011-18  | 406 |    -20.7 |       -3.7 |    -1.13 |                  0.37 |
| every Thursday | 2019-26  | 401 |    -30.7 |        2.3 |    -1.71 |                  0.52 |
| every Thursday | 2023-26  | 197 |    -22.3 |       -6.5 |    -0.59 |                  0.35 |

Verdict: stays WATCH, not a sleeve. Plain Thursdays: UNG -21 / -31 / -22 bp vs ~0 (t -1.1 / -1.7 / -0.6), short sleeve Sharpe 0.37-0.52
(< 0.8). On the calendar's report dates the effect vanishes (t ~0) - but this calendar's gas data looked unreliable (m3_energy_surprise),
so the date test is weak. UNG also has big roll costs/contango that a short benefits from on all days. No change.
