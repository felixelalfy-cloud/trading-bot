"""Russell reconstitution (last Friday of June; from 2026 semi-annual also Dec but history = June) - 13 Dec 2026, worker.
IWM minus SPY (and IWM alone) cumulative return in windows around recon day: [-20,-6], [-5,-1], day 0, [+1,+5], [+6,+20].
Years 2001-26 split 2001-13 / 2014-26. Pass = same sign and t >= 2 in both halves."""
import numpy as np, pandas as pd, yfinance as yf
px = yf.download(['IWM','SPY'], start='2000-06-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
r = px.pct_change().dropna(); ex = r['IWM'] - r['SPY']; idx = r.index
W = {'-20..-6': (-20, -6), '-5..-1': (-5, -1), 'day0': (0, 0), '+1..+5': (1, 5), '+6..+20': (6, 20)}
rows = []
for y in range(2001, 2027):
    fr = pd.date_range(f'{y}-06-01', f'{y}-06-30', freq='W-FRI')[-1]
    i0 = idx.searchsorted(fr)
    if idx[i0] != fr: i0 -= 1 if idx[i0] > fr else 0
    row = {'year': y}
    for k, (a, b) in W.items():
        row[k] = ex.iloc[i0 + a:i0 + b + 1].sum() * 100; row['IWM ' + k] = r['IWM'].iloc[i0 + a:i0 + b + 1].sum() * 100
    rows.append(row)
D = pd.DataFrame(rows).set_index('year')
out = []
for per, a, b in [('2001-13', 2001, 2013), ('2014-26', 2014, 2026)]:
    d = D.loc[a:b]
    for k, (lo, hi) in W.items():
        n = hi - lo + 1
        # baseline: avg excess over same-length windows all year
        base = ex.mean() * n * 100
        for col, bas in [(k, base), ('IWM ' + k, r['IWM'].mean() * n * 100)]:
            x = d[col] - bas
            out.append(dict(period=per, series=col if 'IWM' in col else 'IWM-SPY ' + col, mean_pct=round(d[col].mean(), 2), vs_base=round(x.mean(), 2), t=round(x.mean() / x.std() * np.sqrt(len(x)), 2), hit=round((d[col] > 0).mean(), 2)))
o = pd.DataFrame(out).to_markdown(index=False); print(o)
open('m3_russell_recon.md', 'w').write('# Russell reconstitution windows (13 Dec 2026)\n\n' + __doc__ + '\n\n' + o + '\n')
