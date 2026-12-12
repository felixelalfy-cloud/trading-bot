"""tme (last 3 trading days, 5y/10y yield change) by Fed balance-sheet regime (12 Dec 2026, worker): is the month-end bond
effect different when the Fed is growing (QE) vs shrinking (QT) its balance sheet? WALCL 13-week change at the start of the
window (known: weekly H.4.1). 2003-2026. Expectation-setting only (no rule change unless strong both ways)."""
import numpy as np, pandas as pd
rd = lambda p: pd.to_numeric(pd.read_csv(p, index_col=0, parse_dates=True).iloc[:, 0], errors='coerce').dropna()
w = rd('/tmp/claude-0/fred_WALCL.csv'); w.index += pd.Timedelta(days=1)       # usable Thursday evening
rows = []
for n in ['DGS5', 'DGS10']:
    y = rd(f'fred_{n}.csv'); y = y[y.index >= '2003-06-01']; ix = y.index; d = y.diff() * 100
    ev = []
    for _, g in pd.Series(ix, ix).groupby([ix.year, ix.month]):
        if len(g) < 18: continue
        days = g.iloc[-3:]; start = g.iloc[-4]
        wc = w[:start]
        if len(wc) < 14: continue
        ev.append(dict(day=start, ch=d.loc[days].sum(), qe=wc.iloc[-1] / wc.iloc[-14] - 1))
    E = pd.DataFrame(ev)
    for lab, m in [('balance sheet growing (13w > +1%)', E.qe > 0.01), ('flat (-1%..+1%)', E.qe.abs() <= 0.01), ('shrinking (13w < -1%)', E.qe < -0.01)]:
        x = E[m].ch
        rows.append(dict(yld=n, regime=lab, months=len(x), mean_bp=round(x.mean(), 2), t=round(x.mean() / x.std() * np.sqrt(len(x)), 2) if len(x) > 2 else np.nan))
print(pd.DataFrame(rows).to_markdown(index=False))
