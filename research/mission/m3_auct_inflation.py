"""auct (30y yield change from day -5 close to auction-day close) by INFLATION regime (CPI y/y, 2-month lag) (12 Dec 2026, worker), vs the
average 5-day change. WALCL 13-week change before the window. 2006-2026. Expectation-setting only."""
import numpy as np, pandas as pd
rd = lambda p: pd.to_numeric(pd.read_csv(p, index_col=0, parse_dates=True).iloc[:, 0], errors='coerce').dropna()
cpi = rd('/tmp/claude-0/fred_CPIAUCSL.csv').pct_change(12); cpi.index = cpi.index + pd.DateOffset(months=2)
y = rd('fred_DGS30.csv'); y = y[y.index >= '2006-01-01']; ix = y.index
A = pd.to_datetime(pd.read_csv('auction_dates_30y.csv').date); A = A[(A >= '2006-03-01') & (A <= '2026-12-11')]
base = ((y.shift(-5) - y) * 100).mean()
ev = []
for a in A:
    i = ix.searchsorted(a)
    if i >= len(ix) or ix[i] != a or i < 5: continue
    s = ix[i - 5]; c = cpi[:s].dropna()
    if not len(c): continue
    ev.append(dict(ch=(y.iloc[i] - y.iloc[i - 5]) * 100 - base, inf=c.iloc[-1]))
E = pd.DataFrame(ev); rows = []
for lab, m in [('CPI y/y < 2%', E.inf < 0.02), ('2-3%', (E.inf >= 0.02) & (E.inf <= 0.03)), ('> 3%', E.inf > 0.03)]:
    x = E[m].ch; rows.append(dict(regime=lab, windows=len(x), excess_bp=round(x.mean(), 2), t=round(x.mean() / x.std() * np.sqrt(len(x)), 2)))
print(pd.DataFrame(rows).to_markdown(index=False))
