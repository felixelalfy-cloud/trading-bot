# tme instrument: TLT vs TIP (13 Dec 2026)

tme instrument: TLT/VGLT (live, 0.5) vs TIP (TIPS ETF) vs half/half (13 Dec 2026, worker). TIP month-end window had
per-trade t 2.6 / 2.2 (watch_shadow) and alone Sharpe 0.86/0.83 (m3_tme_tip_mbb.md). Next to core (MRD 1/3 each + ROT 0.5),
no cap, cost 3 bp/side, last 3 trading days. Halves 2006-15 / 2016-26. Change only if +0.05 engine Sharpe in BOTH halves
at equal or lower gross.

| variant                    |   sharpe_06_15 |   sharpe_16_26 |
|:---------------------------|---------------:|---------------:|
| no tme                     |          0.978 |          1.446 |
| TLT 0.5 (live, VGLT proxy) |          1.108 |          1.509 |
| TIP 0.5                    |          1.042 |          1.487 |
| TIP 1.0                    |          1.098 |          1.523 |
| TLT 0.25 + TIP 0.25        |          1.078 |          1.5   |
| TLT 0.5 + TIP 0.5          |          1.158 |          1.541 |
