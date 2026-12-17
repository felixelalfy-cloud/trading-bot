"""17 Dec 2026 (worker, run N): does the Treasury month-end window (tme: last 3 trading days, TLT) differ in Treasury-futures ROLL months
(Feb, May, Aug, Nov: the roll into the next contract happens in the last days before first notice day = month-end)? Window return
per month, roll months vs other months, per period 2003-12 / 2013-26 (TLT) and 1962-2002 proxy is not available here.
Pass for a tilt = roll-minus-other difference same sign with t >= 2 in both periods."""
import numpy as np, pandas as pd, yfinance as yf
p = yf.download(['TLT'], start='2002-08-01', end='2026-12-17', auto_adjust=True, progress=False)['Close'].squeeze()
r = p.pct_change(); idx = r.index; ym = idx.to_period('M')
rev = pd.Series(range(len(idx)), index=idx)[::-1].groupby(ym[::-1]).cumcount()[::-1]
w = r[rev <= 2].groupby(ym[rev <= 2]).sum()
w = w[w.index >= pd.Period('2002-09')]
roll = w.index.month.isin([2, 5, 8, 11])
rows = []
for per, a, b in [('2003-12', '2003', '2012'), ('2013-26', '2013', '2026')]:
    x = w[(w.index >= pd.Period(a + '-01')) & (w.index <= pd.Period(b + '-12'))]; rr = x.index.month.isin([2, 5, 8, 11])
    A, B = x[rr], x[~rr]; t = (A.mean() - B.mean()) / np.sqrt(A.var() / len(A) + B.var() / len(B))
    rows.append(dict(period=per, roll_months_bp=round(A.mean() * 1e4, 1), other_bp=round(B.mean() * 1e4, 1), n_roll=len(A), n_other=len(B), diff_t=round(t, 2),
                     roll_hit=round((A > 0).mean(), 2), other_hit=round((B > 0).mean(), 2)))
T = pd.DataFrame(rows); print(T.to_string())
open('m3_tme_roll.md', 'w').write('# tme window in Treasury-futures roll months (17 Dec 2026, run N)\n\n' + __doc__ + '\n\n' + T.to_markdown(index=False) + '\n')
