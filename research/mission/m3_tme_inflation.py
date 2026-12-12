"""tme (last 3 trading days, 5y/10y yield change) by inflation regime (12 Dec 2026, worker): CPI y/y known at the window start
(CPI for month m-2, conservative publication lag). 1986-2026. Regimes: y/y < 2%, 2-3%, > 3%. Expectation-setting only."""
import numpy as np, pandas as pd
rd = lambda p: pd.to_numeric(pd.read_csv(p, index_col=0, parse_dates=True).iloc[:, 0], errors='coerce').dropna()
cpi = rd('/tmp/claude-0/fred_CPIAUCSL.csv'); yoy = cpi.pct_change(12)
rows = []
for n in ['DGS5', 'DGS10']:
    y = rd(f'fred_{n}.csv'); y = y[y.index >= '1986-01-01']; ix = y.index; d = y.diff() * 100; ev = []
    for (yr, mo), g in pd.Series(ix, ix).groupby([ix.year, ix.month]):
        if len(g) < 18: continue
        known = pd.Timestamp(yr, mo, 1) - pd.DateOffset(months=2)
        if known not in yoy.index or np.isnan(yoy[known]): continue
        ev.append(dict(ch=d.loc[g.iloc[-3:]].sum(), inf=yoy[known]))
    E = pd.DataFrame(ev)
    for lab, m in [('CPI y/y < 2%', E.inf < 0.02), ('2-3%', (E.inf >= 0.02) & (E.inf <= 0.03)), ('> 3%', E.inf > 0.03)]:
        x = E[m].ch; rows.append(dict(yld=n, regime=lab, months=len(x), mean_bp=round(x.mean(), 2), t=round(x.mean() / x.std() * np.sqrt(len(x)), 2)))
print(pd.DataFrame(rows).to_markdown(index=False))
