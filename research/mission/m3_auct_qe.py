"""auct (30y yield change from day -5 close to auction-day close) by Fed balance-sheet regime (12 Dec 2026, worker), vs the
average 5-day change. WALCL 13-week change before the window. 2006-2026. Expectation-setting only."""
import numpy as np, pandas as pd
rd = lambda p: pd.to_numeric(pd.read_csv(p, index_col=0, parse_dates=True).iloc[:, 0], errors='coerce').dropna()
w = rd('/tmp/claude-0/fred_WALCL.csv'); w.index += pd.Timedelta(days=1)
y = rd('fred_DGS30.csv'); y = y[y.index >= '2006-01-01']; ix = y.index
A = pd.to_datetime(pd.read_csv('auction_dates_30y.csv').date); A = A[(A >= '2006-03-01') & (A <= '2026-12-11')]
base = ((y.shift(-5) - y) * 100).mean()
ev = []
for a in A:
    i = ix.searchsorted(a)
    if i >= len(ix) or ix[i] != a or i < 5: continue
    s = ix[i - 5]; wc = w[:s]
    if len(wc) < 14: continue
    ev.append(dict(ch=(y.iloc[i] - y.iloc[i - 5]) * 100 - base, qe=wc.iloc[-1] / wc.iloc[-14] - 1))
E = pd.DataFrame(ev); rows = []
for lab, m in [('growing (13w > +1%)', E.qe > 0.01), ('flat', E.qe.abs() <= 0.01), ('shrinking (13w < -1%)', E.qe < -0.01)]:
    x = E[m].ch; rows.append(dict(regime=lab, windows=len(x), excess_bp=round(x.mean(), 2), t=round(x.mean() / x.std() * np.sqrt(len(x)), 2)))
print(pd.DataFrame(rows).to_markdown(index=False))
