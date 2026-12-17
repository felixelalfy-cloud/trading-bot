"""Macro shock days (17 Dec 2026, run I): oil spike (USO 5d return z > 2), oil crash (z < -2), dollar spike (UUP 5d z > 2), dollar drop
(z < -2), rate spike (TLT 5d z < -2). Outcome: next 20 trading days QQQ / SPY / TLT / GLD vs their unconditional 20d mean.
Events de-clustered (no new event within 20 days of the last). Periods 2008-16 / 2017-26. Pass = same sign, t >= 2 in both."""
import os, numpy as np, pandas as pd, yfinance as yf
H = os.path.dirname(os.path.abspath(__file__))
px = yf.download(['USO', 'UUP', 'TLT', 'QQQ', 'SPY', 'GLD'], start='2007-03-01', end='2026-12-17', auto_adjust=True, progress=False)['Close'].dropna()
r5 = px.pct_change(5); z = r5 / (px.pct_change().rolling(252).std() * np.sqrt(5))
f20 = px.shift(-20) / px - 1
shocks = {'oil spike': z.USO > 2, 'oil crash': z.USO < -2, 'dollar spike': z.UUP > 2, 'dollar drop': z.UUP < -2, 'rate spike': z.TLT < -2}
def decluster(s):
    out, last = [], None
    for d in s[s].index:
        if last is None or (px.index.get_loc(d) - px.index.get_loc(last)) > 20: out.append(d); last = d
    return out
rows = []
for name, s in shocks.items():
    ev = decluster(s.fillna(False))
    for per, a, b in [('2008-16', '2008', '2016'), ('2017-26', '2017', '2026')]:
        e = [d for d in ev if a <= str(d.year) <= b]; r = {'shock': name, 'period': per, 'n': len(e)}
        for t in ['QQQ', 'SPY', 'TLT', 'GLD']:
            base = f20[t].loc[a:b].mean(); x = f20[t].loc[e].dropna() - base
            r[t] = f'{x.mean()*100:+.1f}% (t {x.mean()/(x.std()/np.sqrt(len(x))):+.1f})' if len(x) > 3 else 'n/a'
        rows.append(r)
T = pd.DataFrame(rows); o = T.to_markdown(index=False); print(o)
open(os.path.join(H, 'm3_macro_shocks.md'), 'w').write('# Macro shock days -> next 20 days (17 Dec 2026, run I)\n\n' + __doc__ + '\n\n' + o + '\n')
