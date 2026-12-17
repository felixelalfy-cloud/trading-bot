# Bonds on the first days of the month (17 Dec 2026, run I)

Bond 'hangover' after the month-end rally (17 Dec 2026, run I). tme buys the last 3 days; do long bonds give it back on the first
trading days of the new month (index-extension demand gone)? If yes, a short (or simply: no long) for days +1..+k is a cheap add-on.
Daily returns of TLT/IEF/AGG (and 30y yields DGS30 1986+ for a long sample, sign flipped: falling yield = bond up) on new-month day
1, 2, 3 and days 1-3 vs other days (excluding the tme window). Periods 1986-2005 (yields only) / 2006-15 / 2016-26. Pass = same sign,
t >= 2 in all available periods.
Note: ETF rows labelled 1986-05 cover 2003-05 (ETF start).

Units: bp per day (ETF return, or yield change with sign flipped). t = vs other days.

| series           | period   | d1             | d2             | d3             | d1-3           | tme(last3)     |   other |
|:-----------------|:---------|:---------------|:---------------|:---------------|:---------------|:---------------|--------:|
| TLT              | 1986-05  | -25.0 (t -3.5) | -11.6 (t -1.5) | -15.0 (t -1.7) | -17.2 (t -3.5) | +6.4 (t +0.0)  |     6.3 |
| TLT              | 2006-15  | +2.4 (t -0.1)  | -12.7 (t -1.8) | -29.9 (t -4.1) | -13.4 (t -3.0) | +14.6 (t +2.1) |     3.9 |
| TLT              | 2016-26  | -0.4 (t +0.2)  | +6.5 (t +1.0)  | -3.1 (t -0.1)  | +1.0 (t +0.5)  | +9.8 (t +2.6)  |    -2   |
| IEF              | 1986-05  | -9.2 (t -2.2)  | -5.6 (t -1.1)  | -6.4 (t -1.3)  | -7.1 (t -2.4)  | +2.8 (t -0.2)  |     3.5 |
| IEF              | 2006-15  | +0.1 (t -0.5)  | -1.6 (t -1.0)  | -10.1 (t -3.3) | -3.9 (t -2.4)  | +7.8 (t +2.3)  |     2.3 |
| IEF              | 2016-26  | -0.6 (t +0.1)  | +4.0 (t +1.2)  | -0.6 (t +0.1)  | +0.9 (t +0.8)  | +7.5 (t +4.1)  |    -1   |
| AGG              | 1986-05  | -1.3 (t -0.6)  | -4.2 (t -1.2)  | -1.6 (t -0.7)  | -2.3 (t -1.4)  | +0.8 (t -0.4)  |     2.2 |
| AGG              | 2006-15  | -3.4 (t -1.5)  | +2.0 (t +0.2)  | -3.2 (t -1.7)  | -1.5 (t -1.5)  | +7.3 (t +3.6)  |     1.3 |
| AGG              | 2016-26  | +1.2 (t +0.5)  | +2.8 (t +1.1)  | +1.2 (t +0.5)  | +1.7 (t +1.1)  | +5.3 (t +3.6)  |    -0.3 |
| -dDGS30 (bp yld) | 1986-05  | -0.5 (t -1.1)  | +0.5 (t +1.3)  | +0.0 (t +0.2)  | +0.0 (t +0.2)  | +0.9 (t +4.0)  |    -0   |
| -dDGS30 (bp yld) | 2006-15  | -0.1 (t -0.3)  | -0.7 (t -1.5)  | -2.0 (t -4.2)  | -0.9 (t -3.1)  | +0.9 (t +2.3)  |     0.1 |
| -dDGS30 (bp yld) | 2016-26  | -0.5 (t -0.5)  | +0.2 (t +0.9)  | -0.2 (t +0.1)  | -0.1 (t +0.2)  | +0.5 (t +3.0)  |    -0.2 |
