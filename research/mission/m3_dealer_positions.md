# NY Fed primary-dealer Treasury positions as bond timing (12 Dec 2026, worker) - FAIL

Data: markets.newyorkfed.org/api/pd/get/<keyid>.json (weekly; >21y split only from 2022).

|                                                     |   2013-19 |   2020-26 |
|:----------------------------------------------------|----------:|----------:|
| ('all coupons', '4w change (sd units)', 'IEF', 1)   |     -1.43 |      0.49 |
| ('all coupons', '4w change (sd units)', 'IEF', 4)   |     -0.12 |     -1.78 |
| ('all coupons', '4w change (sd units)', 'TLT', 1)   |     -1.73 |      0.54 |
| ('all coupons', '4w change (sd units)', 'TLT', 4)   |     -0.33 |     -2.31 |
| ('all coupons', 'z level', 'IEF', 1)                |     -0.59 |      0.69 |
| ('all coupons', 'z level', 'IEF', 4)                |     -0.17 |     -0.23 |
| ('all coupons', 'z level', 'TLT', 1)                |     -0.78 |      0.36 |
| ('all coupons', 'z level', 'TLT', 4)                |     -0.7  |     -0.73 |
| ('coupons > 21y', '4w change (sd units)', 'IEF', 1) |    nan    |      0.23 |
| ('coupons > 21y', '4w change (sd units)', 'IEF', 4) |    nan    |      1.83 |
| ('coupons > 21y', '4w change (sd units)', 'TLT', 1) |    nan    |     -0.02 |
| ('coupons > 21y', '4w change (sd units)', 'TLT', 4) |    nan    |      0.97 |
| ('coupons > 21y', 'z level', 'IEF', 1)              |    nan    |      0.24 |
| ('coupons > 21y', 'z level', 'IEF', 4)              |    nan    |      1.12 |
| ('coupons > 21y', 'z level', 'TLT', 1)              |    nan    |     -0.1  |
| ('coupons > 21y', 'z level', 'TLT', 4)              |    nan    |      0.35 |

Verdict: no stable link between dealer inventory (level or 4-week change) and next 1-4 week TLT/IEF returns: signs flip between 2013-19 and 2020-26; only TLT 4w t -2.3 in 2020-26. FAIL. New data source noted.
