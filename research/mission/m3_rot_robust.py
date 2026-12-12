"""Robustness of Hedge B (monthly: hold the better of TLT/GLD by N-month return if > 0, else cash) and 50/50 with MRD.
Lookback grid 3/6/9/12m, asset sets, cash yield ignored (conservative). Periods 2005-15 / 2016-26."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats, alpha
px = yf.download(['QQQ','SMH','XLK','TLT','GLD','IEF','DBC','SPY'], start='2003-01-01', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']; R = C.pct_change(); COST = 0.0003
legs = []
for s in ['QQQ','SMH','XLK']:
    c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]).replace(0, np.nan)
    pos = ((ibs < 0.3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float).shift(1).fillna(0)
    legs.append(pos * R[s] - pos.diff().abs().fillna(0) * COST)
mrd = pd.concat(legs, axis=1).mean(axis=1)
me = C.resample('ME').last()
def rot(assets, n, top=1):
    mom = me[assets] / me[assets].shift(n) - 1
    W = pd.DataFrame(0.0, index=me.index, columns=assets)
    for d in me.index:
        m = mom.loc[d].dropna(); m = m[m > 0].sort_values(ascending=False).head(top)
        for a in m.index: W.at[d, a] = 1 / top
    Wd = W.reindex(C.index, method='ffill').shift(1).fillna(0)
    return (Wd * R[assets]).sum(axis=1) - Wd.diff().abs().sum(axis=1).fillna(0) * COST
q = R['QQQ']; rows = []
for assets in (['TLT','GLD'], ['IEF','GLD'], ['TLT','GLD','IEF'], ['GLD'], ['TLT']):
    for n in (3, 6, 9, 12):
        h = rot(assets, n)
        for per, a, b in [('05-15', '2005', '2015'), ('16-26', '2016', '2026')]:
            x = h.loc[a:b]; cmb = (0.5*mrd + 0.5*h).loc[a:b]; sc = stats(cmb); sh = stats(x)
            rows.append(dict(assets='/'.join(assets), lookback=n, period=per, hedge_sharpe=sh['sharpe'], hedge_cagr=sh['cagr'],
                             combo_sharpe=sc['sharpe'], combo_cagr=sc['cagr'], combo_dd=sc['maxdd'], combo_t=sc['t'],
                             combo_alpha_t=alpha(cmb, q.loc[a:b])['alpha_t']))
D = pd.DataFrame(rows)
piv = D.pivot_table(index=['assets','lookback'], columns='period', values=['combo_sharpe','hedge_sharpe','combo_alpha_t'])
out = ["# Robustness: monthly bond/gold momentum rotation (top-1, positive only) + 50/50 with MRD\n", D.to_markdown(index=False),
       "\n\n## Pivot\n", piv.round(2).to_markdown(),
       f"\n\nMRD alone: 05-15 Sharpe {stats(mrd.loc['2005':'2015'])['sharpe']}, 16-26 {stats(mrd.loc['2016':'2026'])['sharpe']}. "
       f"Median combo Sharpe over the grid: 05-15 {D[D.period=='05-15'].combo_sharpe.median()}, 16-26 {D[D.period=='16-26'].combo_sharpe.median()}."]
open('m3_rot_robust.md', 'w').write("\n".join(out)); print("\n".join(out[2:]))
