"""12 Dec 2026 pm: UUP (dollar) / EFA / IWM as extra ROT candidates (UUP starts 2007 -> periods 2008-15 / 2016-26). ROT variants next to MRD (engine now = MRD + PEAD + ROT; PEAD left out here). Change the live ROT only if a variant beats the
live one (TLT/IAU top-1, cash 0%) in BOTH 2006-15 and 2016-26 by >= 0.05 Sharpe. Cash variant: idle ROT money in SHY (T-bill proxy)."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats
S = ['QQQ','SMH','XLK','TLT','IAU','IEF','DBC','SHY','GLD','UUP','EFA','IWM']
px = yf.download(S, start='2003-01-01', auto_adjust=True, progress=False); C, H, L = px['Close'], px['High'], px['Low']; R = C.pct_change(); idx = C.index; COST = 0.0003
legs = []
for s in ['QQQ','SMH','XLK']:
    c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]).replace(0, np.nan)
    pos = ((ibs < 0.3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float).shift(1).fillna(0)
    legs.append(pos * R[s] - pos.diff().abs().fillna(0) * COST)
mrd = pd.concat(legs, axis=1).mean(axis=1)
last = pd.Series(idx, index=idx).groupby(idx.to_period('M')).transform('max') == idx
def rot(assets, top=1, cash=None, lb=126):
    cols = list(assets) + ([cash] if cash else [])
    mom = C[list(assets)] / C[list(assets)].shift(lb) - 1
    tgt = pd.DataFrame(np.nan, index=idx, columns=cols)
    for d in idx[last]:
        m = mom.loc[d].dropna().sort_values(ascending=False); row = {a: 0.0 for a in cols}
        pick = [a for a in m.index[:top] if m[a] > 0]
        for a in pick: row[a] = 1.0 / top
        if cash: row[cash] = 1.0 - len(pick) / top
        tgt.loc[d] = pd.Series(row)
    W = tgt.ffill().fillna(0).shift(1).fillna(0)
    return (W * R[cols].fillna(0)).sum(axis=1) - W.diff().abs().sum(axis=1).fillna(0) * COST
V = [('LIVE TLT/IAU top1', dict(assets=['TLT','IAU'])), ('TLT/IAU top1 + SHY cash', dict(assets=['TLT','IAU'], cash='SHY')),
     ('TLT/IAU/IEF top1', dict(assets=['TLT','IAU','IEF'])), ('TLT/IAU/DBC top1', dict(assets=['TLT','IAU','DBC'])),
     ('TLT/IAU top2 (50/50)', dict(assets=['TLT','IAU'], top=2)), ('TLT/IAU/IEF/DBC top2', dict(assets=['TLT','IAU','IEF','DBC'], top=2)),
     ('TLT/IAU/DBC top2 + SHY', dict(assets=['TLT','IAU','DBC'], top=2, cash='SHY'))]
V = [V[0], ('TLT/IAU/UUP top1', dict(assets=['TLT','IAU','UUP'])), ('TLT/IAU/UUP top2', dict(assets=['TLT','IAU','UUP'], top=2)),
     ('TLT/IAU/EFA/IWM top1', dict(assets=['TLT','IAU','EFA','IWM']))]
rows = []
for nm, kw in V:
    r = rot(**kw); e = mrd + 0.5 * r
    row = dict(variant=nm)
    for per, a, b in [('08-15', '2008', '2015'), ('16-26', '2016', '2026')]:
        s1 = stats(e.loc[a:b]); s2 = stats(r.loc[a:b])
        row.update({f'engine_sharpe_{per}': s1['sharpe'], f'engine_cagr_{per}': s1['cagr'], f'engine_dd_{per}': s1['maxdd'], f'rot_sharpe_{per}': s2['sharpe']})
    rows.append(row)
D = pd.DataFrame(rows)
b = D.iloc[0]
D['beats_live_both'] = (D['engine_sharpe_08-15'] >= b['engine_sharpe_08-15'] + 0.05) & (D['engine_sharpe_16-26'] >= b['engine_sharpe_16-26'] + 0.05)
md = ["# ROT variants next to MRD (MRD + 0.5 x ROT), 0.03%/side\n", D.to_markdown(index=False)]
open('m3_rot_uup.md', 'w').write("\n".join(md)); print("\n".join(md))
