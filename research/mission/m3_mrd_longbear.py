"""12 Dec 2026 pm (worker): MRD in LONG bears. Days are split by how long the ETF has been below its SMA200 (0 = above;
1-60, 61-120, >120 days below). MRD next-day returns per bucket and period (2000-04 / 05-15 / 16-26 / 2026 H2).
Then a filter fixed in advance: skip new MRD entries when the ETF has been below SMA200 > 120 days. Keep only if engine-core
Sharpe improves in all 3 periods."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats
px = yf.download(['QQQ', 'SMH', 'XLK'], start='1999-01-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']; R = C.pct_change(); COST = 0.0003
rows = []; legs = {}; legsf = {}
for s in ['QQQ', 'SMH', 'XLK']:
    c = C[s]; sma = c.rolling(200).mean(); below = (c < sma).astype(int)
    run = below.groupby((below != below.shift()).cumsum()).cumsum() * below
    ibs = (c - L[s]) / (H[s] - L[s]).replace(0, np.nan)
    sig = ((ibs < 0.3) | ((rsi2(c) < 20) & (c > sma))).astype(float)
    pos = sig.shift(1).fillna(0); nxt = R[s]
    legs[s] = pos * nxt - pos.diff().abs().fillna(0) * COST
    sigf = sig * (run <= 120); posf = sigf.shift(1).fillna(0)
    legsf[s] = posf * nxt - posf.diff().abs().fillna(0) * COST
    bucket = pd.cut(run, [-1, 0, 60, 120, 10000], labels=['above', 'below 1-60', 'below 61-120', 'below >120']).shift(1)
    for per, a, b in [('2000-04', '2000', '2004'), ('2005-15', '2005', '2015'), ('2016-26H1', '2016', '2026-06'), ('2026H2', '2026-07', '2026-12')]:
        m = (pos.loc[a:b] > 0)
        for bk in ['above', 'below 1-60', 'below 61-120', 'below >120']:
            x = nxt.loc[a:b][m & (bucket.loc[a:b] == bk)]
            rows.append(dict(sym=s, period=per, bucket=bk, n=len(x), mean_bp=round(x.mean() * 1e4, 1) if len(x) else None))
T = pd.DataFrame(rows).pivot_table(index=['period', 'bucket'], columns='sym', values='mean_bp').round(1)
N = pd.DataFrame(rows).pivot_table(index=['period', 'bucket'], columns='sym', values='n')
mrd = pd.concat(legs, axis=1).mean(axis=1); mrdf = pd.concat(legsf, axis=1).mean(axis=1)
S = []
for per, a, b in [('2000-04', '2000', '2004'), ('2005-15', '2005', '2015'), ('2016-26', '2016', '2026')]:
    S.append(dict(period=per, live_sharpe=stats(mrd.loc[a:b])['sharpe'], filt_sharpe=stats(mrdf.loc[a:b])['sharpe'],
                  live_cagr=stats(mrd.loc[a:b])['cagr'], filt_cagr=stats(mrdf.loc[a:b])['cagr'], live_dd=stats(mrd.loc[a:b])['maxdd'], filt_dd=stats(mrdf.loc[a:b])['maxdd']))
md = ["# MRD in long bears (12 Dec 2026 pm, worker)", "", "Mean next-day return (bp) on MRD-held days by time below SMA200:", "", T.to_markdown(), "",
      "Held days per bucket:", "", N.to_markdown(), "", "Filter: no new entries after > 120 days below SMA200 (rule fixed in advance):", "", pd.DataFrame(S).to_markdown(index=False)]
open('m3_mrd_longbear.md', 'w').write("\n".join(md)); print("\n".join(md))
