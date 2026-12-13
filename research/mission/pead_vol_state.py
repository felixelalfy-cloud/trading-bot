"""PEAD by market volatility state at the reaction day (13 Dec 2026, worker; expectation for the high-vol start, not a filter).
Events = live rule, x40 excess vs SPY. QQQ 21-day vol (previous close) > 35% / 25-35% / < 25%."""
import numpy as np, pandas as pd, yfinance as yf
q = yf.download('QQQ', start='2003-01-01', end='2026-12-12', auto_adjust=True, progress=False)['Close'].squeeze()
vol = (q.pct_change().rolling(21).std() * np.sqrt(252)).shift(1)
rows = []
for nm, f in [('live107', 'pead_events.csv'), ('wide', 'pead_events_wide.csv')]:
    e = pd.read_csv(f, parse_dates=['day']); e = e[(e.gap >= 5) & e.held & (e.surprise > 0)].dropna(subset=['x40'])
    e = e[e.day >= '2004-01-01'].copy(); e['v'] = vol.reindex(e.day).values
    for st, m in [('> 35%', e.v > 0.35), ('25-35%', (e.v > 0.25) & (e.v <= 0.35)), ('< 25%', e.v <= 0.25)]:
        x = e[m].x40; rows.append(dict(set=nm, qqq_vol=st, n=len(x), mean_x40=round(x.mean(), 2), t=round(x.mean() / x.std() * np.sqrt(len(x)), 2), hit=round((x > 0).mean(), 2)))
o = pd.DataFrame(rows).to_markdown(index=False); print(o)
open('pead_vol_state.md', 'w').write('# PEAD by market volatility state (13 Dec 2026)\n\n' + __doc__ + '\n\n' + o + '\n')
