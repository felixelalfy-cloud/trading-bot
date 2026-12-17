# MRD overnight vs next-day split (17 Dec 2026, run I)

MRD: how much of the profit comes overnight (close -> next open) vs next day (open -> close)? (17 Dec 2026, run I)
If the dip bounce is mostly overnight, an 'exit at next open' variant (market-on-open, re-enter at 15:50 if the signal is still on)
could keep the profit with less day risk. Live rule from tools/core_shadow.py (each leg 1/3), cost 0.03%/side, open-exit variant pays
the round trip every held day. Periods 2006-15 (unseen) / 2016-26. Pass for a change = Sharpe +0.05 in both.

| period    |   live_sharpe |   live_pct_yr |   overnight_part_pct_yr |   day_part_pct_yr |   open_exit_sharpe |   open_exit_pct_yr |
|:----------|--------------:|--------------:|------------------------:|------------------:|-------------------:|-------------------:|
| 2006-2015 |          0.67 |           8.7 |                     5.2 |               6.5 |               0.03 |                0.2 |
| 2016-2026 |          1.38 |          22.6 |                    11   |              14.6 |               0.59 |                6.2 |
| 2023-2026 |          1.19 |          21.4 |                    16.4 |               8.1 |               0.92 |               11.4 |
