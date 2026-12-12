"""12 Dec 2026 (worker): VIX term-structure filter. FRED VIXCLS (1m) and VXVCLS (3m, from Dec 2007). Fixed in advance:
hold QQQ (or SPY) on day t+1 if VIX(t) < VIX3M(t) (contango = calm), else cash. Values are closes known at t (CBOE),
trade at the t close -> held from t+1. Cost 0.03%/side. Also as an overlay on MRD core? no (no tuning of the core)."""
import pandas as pd, numpy as np, yfinance as yf
from lib import stats, alpha
v1 = pd.read_csv('fred_VIXCLS.csv', index_col=0, parse_dates=True).iloc[:, 0].apply(pd.to_numeric, errors='coerce')
v3 = pd.read_csv('fred_VXVCLS.csv', index_col=0, parse_dates=True).iloc[:, 0].apply(pd.to_numeric, errors='coerce')
px = yf.download(['QQQ', 'SPY'], start='2007-12-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']; r = px.pct_change()
V = pd.concat([v1, v3], axis=1).reindex(r.index).ffill(); on = (V.iloc[:, 0] < V.iloc[:, 1]).astype(float).shift(1)
rows = []
for eq in ['QQQ', 'SPY']:
    strat = on * r[eq] - on.diff().abs() * 0.0003
    for per, a, b in [('2008-15', '2008', '2015'), ('2016-26', '2016', '2026')]:
        x = strat.loc[a:b].dropna(); q = r[eq].loc[x.index]
        rows.append(dict(eq=eq, period=per, **stats(x), bh_sharpe=stats(q)['sharpe'], bh_cagr=stats(q)['cagr'], bh_dd=stats(q)['maxdd'], **alpha(x, q),
                         expo=round(on.loc[x.index].mean(), 2), switches_yr=round(on.loc[a:b].diff().abs().sum() / (len(x) / 252), 1)))
D = pd.DataFrame(rows); print(D.to_string())
open('m3_vix_ts.md', 'w').write('# VIX term-structure filter (12 Dec 2026)\n\n' + D.to_markdown(index=False) + '\n')
