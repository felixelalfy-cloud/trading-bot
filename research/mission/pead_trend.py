"""PEAD x market trend (13 Dec 2026, worker): events (live rule) split by SPY above / below its 200-day average on the
reaction day. Outcome x40. If drift is much weaker below the SMA200 in both halves and both sets (t >= 2) -> a gate."""
import numpy as np, pandas as pd, yfinance as yf
spy = yf.download('SPY', start='2004-01-01', end='2026-12-12', auto_adjust=True, progress=False)['Close'].squeeze()
up = (spy > spy.rolling(200).mean())
rows = []
for nm, f in [('live107', 'pead_events.csv'), ('wide', 'pead_events_wide.csv'), ('mid', 'pead_events_mid.csv')]:
    e = pd.read_csv(f, parse_dates=['day']); e = e[(e.gap >= 5) & e.held & (e.surprise > 0)].dropna(subset=['x40'])
    e = e[e.day >= '2006-01-01'].copy(); e['up'] = up.reindex(e.day).values
    for per, a, b in [('2006-15', '2006', '2015'), ('2016-26', '2016', '2026')]:
        x = e[(e.day >= a) & (e.day <= b + '-12-31')]; u, d = x[x.up == True].x40, x[x.up == False].x40
        rows.append(dict(set=nm, period=per, n_up=len(u), up_x40=round(u.mean(), 2), n_down=len(d), down_x40=round(d.mean(), 2),
                         t_up_minus_down=round((u.mean() - d.mean()) / np.sqrt(u.var() / len(u) + d.var() / len(d)), 2)))
o = pd.DataFrame(rows).to_markdown(index=False); print(o)
open('pead_trend.md', 'w').write('# PEAD x market trend (13 Dec 2026)\n\n' + __doc__ + '\n\n' + o + '\n')
