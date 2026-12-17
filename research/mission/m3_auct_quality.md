# 30y auction quality as a signal (17 Dec 2026, run H)

209 30y bond auctions with data (TIPS out). weak = bid-to-cover below / dealer share above trailing 8-auction median. bp of TLT.

| test | split | half | n weak/strong | weak bp | strong bp | t |
|---|---|---|---|---|---|---|
| H1 next pre-window short | weak_btc | 2003-2014 | 31/36 | +19 | +16 | +0.05 |
| H1 next pre-window short | weak_btc | 2015-2026 | 73/68 | +16 | +66 | -1.53 |
| H1 next pre-window short | weak_dlr | 2003-2014 | 29/38 | +13 | +21 | -0.15 |
| H1 next pre-window short | weak_dlr | 2015-2026 | 63/78 | +29 | +49 | -0.62 |
| H2 TLT days +1..+3 | weak_btc | 2003-2014 | 31/36 | +17 | +63 | -1.31 |
| H2 TLT days +1..+3 | weak_btc | 2015-2026 | 73/69 | -19 | -7 | -0.55 |
| H2 TLT days +1..+3 | weak_dlr | 2003-2014 | 29/38 | +19 | +59 | -1.15 |
| H2 TLT days +1..+3 | weak_dlr | 2015-2026 | 63/79 | -20 | -8 | -0.49 |

Verdict:
- H1 next pre-window short by weak_btc: FAIL (t +0.05/-1.53)
- H1 next pre-window short by weak_dlr: FAIL (t -0.15/-0.62)
- H2 TLT days +1..+3 by weak_btc: FAIL (t -1.31/-0.55)
- H2 TLT days +1..+3 by weak_dlr: FAIL (t -1.15/-0.49)

Latest auctions: 2026-07-09 btc 2.44 dealer 9%, 2026-08-13 btc 2.39 dealer 9%, 2026-09-10 btc 2.61 dealer 2%, 2026-10-08 btc 2.54 dealer 7%
