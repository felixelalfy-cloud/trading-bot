"""Block bootstrap (21-day blocks, 2000 draws) of daily returns: MRD alone, MRD + 0.5 ROT, QQQ, for 2006-15 (unseen for both rules)
and 2016-26. Gives a 90% range for Sharpe and the chance that the engine beats QQQ's Sharpe in a random 10-year path."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2
px = yf.download(['QQQ','SMH','XLK','TLT','IAU'], start='2003-01-01', auto_adjust=True, progress=False); C, H, L = px['Close'], px['High'], px['Low']; R = C.pct_change(); idx = C.index; COST = 0.0003
legs = []
for s in ['QQQ','SMH','XLK']:
    c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]).replace(0, np.nan)
    pos = ((ibs < 0.3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float).shift(1).fillna(0)
    legs.append(pos * R[s] - pos.diff().abs().fillna(0) * COST)
mrd = pd.concat(legs, axis=1).mean(axis=1)
last = pd.Series(idx, index=idx).groupby(idx.to_period('M')).transform('max') == idx
mom = C[['TLT','IAU']] / C[['TLT','IAU']].shift(126) - 1; tgt = pd.DataFrame(np.nan, index=idx, columns=['TLT','IAU'])
for d in idx[last]:
    m = mom.loc[d].dropna(); m = m[m > 0]; row = {'TLT': 0.0, 'IAU': 0.0}
    if len(m): row[m.idxmax()] = 1.0
    tgt.loc[d] = pd.Series(row)
W = tgt.ffill().fillna(0).shift(1).fillna(0); rot = (W * R[['TLT','IAU']]).sum(axis=1) - W.diff().abs().sum(axis=1).fillna(0) * COST
X = pd.DataFrame({'MRD': mrd, 'MRD+0.5ROT': mrd + 0.5 * rot, 'QQQ': R['QQQ']}).dropna()
rng = np.random.default_rng(7); out = []
for per, a, b in [('2006-15', '2006', '2015'), ('2016-26', '2016', '2026')]:
    x = X.loc[a:b].values; n = len(x); B = 21; nb = n // B
    sh = []
    for _ in range(2000):
        st = rng.integers(0, n - B, nb); smp = np.concatenate([x[s:s + B] for s in st])
        sh.append(smp.mean(0) / smp.std(0) * np.sqrt(252))
    sh = np.array(sh)
    for j, nm in enumerate(X.columns):
        out.append(dict(period=per, name=nm, sharpe_p05=round(np.percentile(sh[:, j], 5), 2), median=round(np.median(sh[:, j]), 2),
                        p95=round(np.percentile(sh[:, j], 95), 2), P_sharpe_below_0=f"{(sh[:, j] < 0).mean()*100:.1f}%",
                        P_beats_QQQ=f"{(sh[:, j] > sh[:, 2]).mean()*100:.0f}%" if nm != 'QQQ' else ''))
md = ["# Block bootstrap (21d blocks, 2000 paths) of Sharpe\n", pd.DataFrame(out).to_markdown(index=False)]
open('m4_bootstrap.md', 'w').write("\n".join(md)); print("\n".join(md))
