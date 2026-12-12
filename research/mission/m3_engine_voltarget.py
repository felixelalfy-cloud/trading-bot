"""Vol-target overlay for the whole paper engine (MRD + 0.33 GLD TOM + 0.5 ROT). Scale = clip(target / realized vol(lookback), 0.25, cap),
decided on yesterday's data; extra cost = |scale change| x gross x 0.03%. Fixed grid: target 10/12/15%, lookback 21/63, cap 1.0/1.5."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats, alpha
px = yf.download(['QQQ','SMH','XLK','TLT','GLD','IAU'], start='2003-01-01', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']; R = C.pct_change(); COST = 0.0003; idx = C.index
legs = []
for s in ['QQQ','SMH','XLK']:
    c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]).replace(0, np.nan)
    pos = ((ibs < 0.3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float).shift(1).fillna(0)
    legs.append(pos * R[s] - pos.diff().abs().fillna(0) * COST)
mrd = pd.concat(legs, axis=1).mean(axis=1)
last = pd.Series(idx, index=idx).groupby(idx.to_period('M')).transform('max') == idx
tpos = pd.Series(0.0, index=idx)
for i in np.where(last)[0]: tpos.iloc[i+1:i+4] = 1.0
tom = tpos * R['GLD'] - tpos.diff().abs().fillna(0) * COST
mom = C[['TLT','IAU']] / C[['TLT','IAU']].shift(126) - 1
tgt = pd.DataFrame(np.nan, index=idx, columns=['TLT','IAU'])
for d in idx[last]:
    m = mom.loc[d].dropna(); m = m[m > 0]; row = {'TLT': 0.0, 'IAU': 0.0}
    if len(m): row[m.idxmax()] = 1.0
    tgt.loc[d] = pd.Series(row)
W = tgt.ffill().fillna(0).shift(1).fillna(0)
rot = (W * R[['TLT','IAU']]).sum(axis=1) - W.diff().abs().sum(axis=1).fillna(0) * COST
eng = (mrd + 0.33 * tom + 0.5 * rot).loc['2006':]
q = R['QQQ'].loc['2006':]; rows = []
def per(r, nm, **kw):
    for p, a, b in [('2006-15', '2006', '2015'), ('2016-26', '2016', '2026')]:
        x = r.loc[a:b]; rows.append(dict(name=nm, period=p, **stats(x), **alpha(x, q.loc[a:b]), **kw))
per(eng, 'engine (no overlay)')
for t in (0.10, 0.12, 0.15):
    for lb in (21, 63):
        for cap in (1.0, 1.5):
            v = eng.rolling(lb).std() * np.sqrt(252)
            sc = (t / v).clip(0.25, cap).shift(1).fillna(1.0)
            r = sc * eng - sc.diff().abs().fillna(0) * 1.0 * COST
            per(r, f'target {t:.0%} lb {lb} cap {cap}', avg_scale=round(sc.mean(), 2))
D = pd.DataFrame(rows)
md = ["# Vol-target overlay on the whole engine (MRD + 0.33 TOM + 0.5 ROT)\n", D.to_markdown(index=False)]
open('m3_engine_voltarget.md', 'w').write("\n".join(md)); print("\n".join(md))
