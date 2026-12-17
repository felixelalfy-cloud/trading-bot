# tme window in Treasury-futures roll months (17 Dec 2026, run N)

17 Dec 2026 (worker, run N): does the Treasury month-end window (tme: last 3 trading days, TLT) differ in Treasury-futures ROLL months
(Feb, May, Aug, Nov: the roll into the next contract happens in the last days before first notice day = month-end)? Window return
per month, roll months vs other months, per period 2003-12 / 2013-26 (TLT) and 1962-2002 proxy is not available here.
Pass for a tilt = roll-minus-other difference same sign with t >= 2 in both periods.

| period   |   roll_months_bp |   other_bp |   n_roll |   n_other |   diff_t |   roll_hit |   other_hit |
|:---------|-----------------:|-----------:|---------:|----------:|---------:|-----------:|------------:|
| 2003-12  |             46.6 |       37.9 |       40 |        80 |     0.29 |       0.65 |        0.65 |
| 2013-26  |             41.2 |       23.4 |       56 |       112 |     0.94 |       0.68 |        0.57 |

Verdict: no tilt. Roll months are a bit stronger in both periods (+47 vs +38 bp, +41 vs +23 bp per window) but t 0.3 / 0.9. tme stays flat 50%.
