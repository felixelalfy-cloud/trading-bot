"""Ex-dividend day in ETFs (13 Dec 2026, worker). Total return (adjusted close) on the ex-day vs other days.
If the price drops by less than the dividend (tax-driven), buying the cum-day close and selling the ex-day close earns it.
ETFs fixed in advance: SPY QQQ IWM XLU XLP VNQ (quarterly), TLT IEF LQD HYG PFF AGG (monthly). Halves 2005-15 / 2016-26.
Cost of the 1-day trade 0.06% round trip. Pass = same sign, |t| >= 2 both halves AND > cost."""
import numpy as np, pandas as pd, yfinance as yf
U = ['SPY','QQQ','IWM','XLU','XLP','VNQ','TLT','IEF','LQD','HYG','PFF','AGG']
rows = []
for s in U:
    t = yf.Ticker(s); h = t.history(start='2004-06-01', end='2026-12-12', auto_adjust=True)
    h.index = h.index.tz_localize(None).normalize(); r = h.Close.pct_change().dropna()
    ex = set(t.dividends.index.tz_localize(None).normalize())
    m = pd.Series(r.index.isin(list(ex)), index=r.index)
    for per, a, b in [('2005-15', '2005', '2015'), ('2016-26', '2016', '2026')]:
        x = r.loc[a:b]; mm = m.loc[a:b]; a1, b1 = x[mm], x[~mm]
        if len(a1) < 5: continue
        tt = (a1.mean() - b1.mean()) / np.sqrt(a1.var() / len(a1) + b1.var() / len(b1))
        rows.append(dict(sym=s, period=per, n_ex=len(a1), ex_bp=round(a1.mean() * 1e4, 1), other_bp=round(b1.mean() * 1e4, 1), t=round(tt, 2)))
o = pd.DataFrame(rows).to_markdown(index=False); print(o)
open('m3_exdiv.md', 'w').write('# Ex-dividend day in ETFs (13 Dec 2026)\n\n' + __doc__ + '\n\n' + o + '\n')
