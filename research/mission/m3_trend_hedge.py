"""12 Dec 2026 (worker) path 3: cross-asset trend sleeve as a crash hedge NEXT TO MRD.
Hedge rule (fixed in advance, monthly, decided at month-end close, held next month):
  if QQQ < its 10-month SMA -> hold the assets among TLT/GLD/IEF with positive 6-month return (equal weight), else cash (0%).
  if QQQ >= SMA -> cash (MRD already gives equity exposure).
Variant B: hedge always on = best of TLT/GLD by 6m momentum if positive (classic managed-futures-lite).
MRD = live rule (IBS<0.3 OR (RSI2<20 & close>SMA200)), 1/3 QQQ/SMH/XLK, cost 0.03%/side per entry/exit day.
Judge the combo on 2005-15 (MRD unseen) and 2016-26. Costs on hedge 0.03%/side per weight change."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats, alpha
px = yf.download(['QQQ','SMH','XLK','TLT','GLD','IEF','SPY'], start='2003-01-01', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']; R = C.pct_change()
COST = 0.0003
legs = []
for s in ['QQQ','SMH','XLK']:
    c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]).replace(0, np.nan)
    on = ((ibs < 0.3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float)
    pos = on.shift(1).fillna(0)                       # decided at close, earns next day
    legs.append(pos * R[s] - pos.diff().abs().fillna(0) * COST)
mrd = pd.concat(legs, axis=1).mean(axis=1)
# monthly hedge
me = C.resample('ME').last(); sma10 = me['QQQ'].rolling(10).mean(); mom6 = me / me.shift(6) - 1
def weights(always):
    W = pd.DataFrame(0.0, index=me.index, columns=['TLT','GLD','IEF'])
    for d in me.index:
        if not always and not (me.at[d,'QQQ'] < sma10.at[d]): continue
        pick = [a for a in (['TLT','GLD','IEF'] if not always else ['TLT','GLD']) if mom6.at[d, a] > 0]
        if always and pick: pick = [max(pick, key=lambda a: mom6.at[d, a])]
        for a in pick: W.at[d, a] = 1 / len(pick)
    Wd = W.reindex(C.index, method='ffill').shift(1).fillna(0)   # month-end decision, applied from next day
    r = (Wd * R[['TLT','GLD','IEF']]).sum(axis=1) - Wd.diff().abs().sum(axis=1).fillna(0) * COST
    return r, Wd.sum(axis=1)
hA, expA = weights(False); hB, expB = weights(True)
q = R['QQQ']
out = ["# Path 3: trend crash hedge next to MRD\n", "Hedge A: only when QQQ < 10m SMA, hold TLT/GLD/IEF with positive 6m momentum. Hedge B: always hold best of TLT/GLD if 6m mom > 0. Cost 0.03%/side.\n"]
rows = []
for per, a, b in [('2005-2015 (MRD unseen)', '2005', '2015'), ('2016-2026', '2016', '2026'), ('2008 only', '2008', '2008'), ('2022 only', '2022', '2022')]:
    for nm, r in [('MRD', mrd), ('Hedge A', hA), ('Hedge B', hB), ('MRD + Hedge A (1x+1x when on)', mrd + hA),
                  ('50/50 MRD + Hedge B', 0.5*mrd + 0.5*hB), ('QQQ B&H', q)]:
        x = r.loc[a:b]; s = stats(x); al = alpha(x, q.loc[a:b])
        rows.append(dict(period=per, name=nm, **s, **al, corr_mrd=round(x.corr(mrd.loc[a:b]), 2)))
out.append(pd.DataFrame(rows).to_markdown(index=False))
out.append(f"\nHedge A average exposure 2005-26: {expA.loc['2005':].mean()*100:.0f}% of days; Hedge B: {expB.loc['2005':].mean()*100:.0f}%. MRD+Hedge A max gross = 1x MRD + 1x hedge.\n")
yr = pd.DataFrame({k: v.loc['2005':].groupby(v.loc['2005':].index.year).apply(lambda x: (1+x).prod()-1)*100 for k, v in [('MRD', mrd), ('HedgeA', hA), ('MRD+A', mrd+hA), ('QQQ', q)]}).round(1)
out.append("## Per year %\n\n" + yr.T.to_markdown())
open('m3_trend_hedge.md', 'w').write("\n".join(out)); print("\n".join(out))
