# MRD in long bears (12 Dec 2026 pm, worker)

Mean next-day return (bp) on MRD-held days by time below SMA200:

|                               |   QQQ |   SMH |   XLK |
|:------------------------------|------:|------:|------:|
| ('2000-04', 'above')          |  34.9 |  -8   |  17.7 |
| ('2000-04', 'below 1-60')     |  50.9 |   3.6 |  14.4 |
| ('2000-04', 'below 61-120')   | -57.3 |  17.2 | -84.9 |
| ('2000-04', 'below >120')     |  31.6 |   9.7 |  22.1 |
| ('2005-15', 'above')          |   5.9 |   6.4 |   4.5 |
| ('2005-15', 'below 1-60')     |  29.1 |  18.9 |  14.9 |
| ('2005-15', 'below 61-120')   |  49.7 |  57.3 |  25.3 |
| ('2005-15', 'below >120')     | 138.2 |  49   |  68.3 |
| ('2016-26H1', 'above')        |  21.3 |  31.4 |  22.1 |
| ('2016-26H1', 'below 1-60')   |  58.6 |  94.5 |  75   |
| ('2016-26H1', 'below 61-120') |  -7.7 |  55.2 |  96.9 |
| ('2016-26H1', 'below >120')   |  51.3 |  62.7 | nan   |
| ('2026H2', 'above')           |  -5.4 | -43.2 | -36.7 |
| ('2026H2', 'below 1-60')      |  74.8 |  24.8 |  70.9 |

Held days per bucket:

|                               |   QQQ |   SMH |   XLK |
|:------------------------------|------:|------:|------:|
| ('2000-04', 'above')          |   187 |   204 |   197 |
| ('2000-04', 'below 1-60')     |   114 |   115 |   141 |
| ('2000-04', 'below 61-120')   |    51 |    65 |    54 |
| ('2000-04', 'below >120')     |   101 |    64 |   106 |
| ('2005-15', 'above')          |   684 |   598 |   681 |
| ('2005-15', 'below 1-60')     |   176 |   230 |   177 |
| ('2005-15', 'below 61-120')   |    25 |    87 |    33 |
| ('2005-15', 'below >120')     |    15 |    47 |    37 |
| ('2016-26H1', 'above')        |   651 |   717 |   669 |
| ('2016-26H1', 'below 1-60')   |   121 |   123 |   123 |
| ('2016-26H1', 'below 61-120') |    19 |    21 |    23 |
| ('2016-26H1', 'below >120')   |    30 |    18 |     0 |
| ('2026H2', 'above')           |    39 |    39 |    36 |
| ('2026H2', 'below 1-60')      |     7 |     7 |     7 |
| ('2026H2', 'below 61-120')    |     0 |     0 |     0 |
| ('2026H2', 'below >120')      |     0 |     0 |     0 |

Filter: no new entries after > 120 days below SMA200 (rule fixed in advance):

| period   |   live_sharpe |   filt_sharpe |   live_cagr |   filt_cagr |   live_dd |   filt_dd |
|:---------|--------------:|--------------:|------------:|------------:|----------:|----------:|
| 2000-04  |          0.35 |          0.25 |         5.9 |         3.2 |     -35.7 |     -40.3 |
| 2005-15  |          0.65 |          0.52 |         7.6 |         5.6 |     -15.8 |     -15.8 |
| 2016-26  |          1.36 |          1.35 |        23.3 |        22.5 |     -19.3 |     -19.3 |
## Verdict: FAIL (filter), insight kept
- Skipping entries after > 120 days below SMA200 lowers Sharpe in all periods (0.35->0.25, 0.65->0.52, 1.36->1.35). Long-bear dips are historically MRD's best days (05-15: +49..+138 bp).
- 2026 H2 losses came from dips bought while still ABOVE SMA200 at the start of the chip sell-off (SMH -43, XLK -37 bp per held day, 39 days); the 7 below-SMA days earned +25..+75 bp. Normal for a topping market; no rule fixes it without hurting history.
