# Treasury mid-month settlement and long bonds (17 Dec 2026, run I)

Treasury mid-month settlement (17 Dec 2026, run I). Coupon notes/bonds settle on the 15th (biggest in refunding months Feb/May/Aug/Nov,
when the 3y/10y/30y refunding settles). Dealers must finance new supply into settlement -> long bonds weaker on the 3 trading days up to
the settlement day, then relief? TLT daily returns on days -2..0 and +1..+2 around the first trading day >= 15th, refunding months vs
other months, vs all other days (excluding the tme window). Periods 2003-14 / 2015-26; 30y yields (DGS30) 1986-2002 as an extra test.
Pass = same sign, t >= 2 in all periods.

bp per day; t vs other days (tme window excluded).

| series          | period    | pre -2..0 refund   | pre -2..0 other   | post +1..+2 refund   | post +1..+2 other   |
|:----------------|:----------|:-------------------|:------------------|:---------------------|:--------------------|
| TLT bp          | 2003-14   | +13.6 (t +1.8)     | +2.3 (t +0.7)     | +8.7 (t +1.1)        | +14.1 (t +2.4)      |
| TLT bp          | 2015-26   | -4.0 (t -0.2)      | +5.4 (t +1.2)     | +5.5 (t +0.9)        | -6.4 (t -0.6)       |
| -dDGS30 bp(yld) | 1986-2002 | +0.5 (t +1.3)      | +0.1 (t +0.5)     | -0.3 (t -0.6)        | -0.4 (t -1.1)       |
| -dDGS30 bp(yld) | 2003-14   | +0.9 (t +2.1)      | -0.1 (t +0.3)     | +0.4 (t +1.0)        | +0.8 (t +2.5)       |
| -dDGS30 bp(yld) | 2015-26   | -0.1 (t +0.4)      | +0.1 (t +1.1)     | +0.1 (t +0.9)        | -0.2 (t +0.1)       |
