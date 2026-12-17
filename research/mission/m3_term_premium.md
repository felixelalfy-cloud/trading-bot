# Term premium (Kim-Wright 10y) -> long bonds (17 Dec 2026, run J)

data to 2026-12-11; now 0.85% (1m change -0.07).

## Q1 next-month TLT
| half | n | beta level bp/z | t | beta 1m change bp/z | t |
|---|---|---|---|---|---|
| 2003-2014 | 144 | +61 | +1.89 | +17 | +0.52 |
| 2015-2026 | 143 | +18 | +0.55 | -17 | -0.54 |

## Q2 tme window (day -4 close -> last day close), split at the half's median
| half | split | high: mean bp (n) | low: mean bp (n) | diff t |
|---|---|---|---|---|
| 2003-2014 | lvl | +52 (72) | +28 (72) | +1.03 |
| 2003-2014 | chg | +44 (72) | +35 (72) | +0.40 |
| 2015-2026 | lvl | +19 (71) | +38 (72) | -0.88 |
| 2015-2026 | chg | +35 (71) | +23 (72) | +0.55 |

Verdict: FAIL. Level -> next-month TLT t +1.9 (2003-14) but +0.55 (2015-26); change ~0. tme is not stronger at high/rising term premium (diff t -0.9..+1.0, sign flips) -> keep flat tme sizing.
