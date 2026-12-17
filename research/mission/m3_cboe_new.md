# New Cboe indexes: MRD size tilt and QQQ timing (17 Dec 2026, run H)

HIGH = feature above its trailing 252-day median at the close (point-in-time). A = MRD next-day return per entry after 0.06% round trip (bp). B = next 20d QQQ return, non-overlapping blocks (%).

| feature | half | A n hi/lo | A hi bp | A lo bp | A t | B n hi/lo | B hi % | B lo % | B t |
|---|---|---|---|---|---|---|---|---|---|
| VVIX | 2007-2016 | 1437/978 | +15.5 | +1.3 | +2.25 | 66/57 | +1.39 | +0.66 | +0.76 |
| VVIX | 2017-2026 | 1537/873 | +36.6 | +8.8 | +3.40 | 59/66 | +1.81 | +1.29 | +0.54 |
| COR3M | 2007-2016 | 1348/1112 | +18.2 | -1.1 | +3.13 | 64/62 | +1.55 | +0.50 | +1.13 |
| COR3M | 2017-2026 | 1129/1281 | +40.3 | +14.4 | +3.06 | 44/81 | +2.23 | +1.16 | +0.96 |
| COR1M | 2007-2016 | 1426/1034 | +19.2 | -4.0 | +3.83 | 68/58 | +1.89 | +0.02 | +2.03 |
| COR1M | 2017-2026 | 1208/1202 | +43.8 | +9.1 | +4.20 | 52/73 | +1.94 | +1.25 | +0.67 |
| DSPX | 2015-2020 | 769/584 | +43.9 | -0.5 | +4.91 | 40/32 | +1.47 | +1.92 | -0.40 |
| DSPX | 2021-2026 | 912/595 | +27.7 | +13.4 | +1.41 | 40/34 | +1.06 | +1.32 | -0.20 |
| VIX/VIX3M | 2010-2017 | 1106/662 | +7.8 | +9.6 | -0.29 | 42/52 | +1.71 | +1.36 | +0.41 |
| VIX/VIX3M | 2018-2026 | 1423/810 | +34.9 | +9.6 | +3.09 | 58/54 | +1.11 | +1.92 | -0.78 |
| VVIX/VIX | 2007-2016 | 1128/1287 | +5.1 | +13.9 | -1.38 | 62/61 | +0.91 | +1.20 | -0.30 |
| VVIX/VIX | 2017-2026 | 1089/1321 | +9.9 | +40.2 | -3.81 | 68/57 | +1.67 | +1.38 | +0.30 |

Verdict lines (others = FAIL):
- VVIX MRD tilt: PASS-candidate (t +2.25/+3.40)
- COR3M MRD tilt: PASS-candidate (t +3.13/+3.06)
- COR1M MRD tilt: PASS-candidate (t +3.83/+4.20)
- DSPX MRD tilt: watch (t +4.91/+1.41)
- VVIX/VIX MRD tilt: watch (t -1.38/-3.81)
