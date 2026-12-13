"""Ratio mean reversion on economically linked pairs (13 Dec 2026, worker). Pairs fixed in advance: GLD/SLV, GLD/GDX,
XLE/USO, EWA/EWC, XLK/SMH, IEF/TLT. Signal: z-score of log ratio vs 20-day mean/sd; |z| > 2 -> long the cheap leg,
short the rich leg (dollar neutral, 0.5/0.5), exit when |z| < 0.5 or after 10 days. Cost 0.03%/side per leg.
Halves 2007-16 / 2017-26. Pass = Sharpe >= 0.8 and t >= 2 both halves."""
import numpy as np, pandas as pd, yfinance as yf
from lib import stats
P = [('GLD','SLV'),('GLD','GDX'),('XLE','USO'),('EWA','EWC'),('XLK','SMH'),('IEF','TLT')]
px = yf.download(sorted({s for p in P for s in p}), start='2006-06-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
R = px.pct_change().fillna(0); rows = []
for a, b in P:
    lr = np.log(px[a] / px[b]).dropna(); z = (lr - lr.rolling(20).mean()) / lr.rolling(20).std()
    pos = pd.Series(0.0, index=lr.index); cur = 0; age = 0
    for i, d in enumerate(lr.index):
        zz = z.iloc[i]
        if cur != 0:
            age += 1
            if abs(zz) < 0.5 or age >= 10: cur = 0
        if cur == 0 and np.isfinite(zz) and abs(zz) > 2: cur = -np.sign(zz); age = 0   # z>2: a rich -> short a, long b
        pos.iloc[i] = cur
    p = pos.shift(1).fillna(0)
    r = p * 0.5 * (R[a] - R[b]).reindex(p.index) - p.diff().abs().fillna(0) * 0.0003
    for per, x0, x1 in [('2007-16', '2007', '2016'), ('2017-26', '2017', '2026')]:
        s = stats(r.loc[x0:x1]); rows.append(dict(pair=f'{a}/{b}', period=per, **s, days_in=int((p.loc[x0:x1] != 0).sum())))
o = pd.DataFrame(rows).to_markdown(index=False); print(o)
open('m3_ratio_mr.md', 'w').write('# Ratio mean reversion on linked pairs (13 Dec 2026)\n\n' + __doc__ + '\n\n' + o + '\n')
