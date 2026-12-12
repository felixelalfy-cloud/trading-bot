"""Credit-spread timing for Nasdaq (12 Dec 2026, worker). Rule fixed in advance: at each month-end, hold QQQ if the HYG/IEF ratio
is above its N-day average (N = 50, 100, 200), else IEF. Monthly -> ~low turnover (IBKR-friendly). Compare QQQ>SMA200 (month-end)
and QQQ buy & hold. Cost 0.10%/side. Periods 2008-15 / 2016-26. Pass = Sharpe >= 0.8, t >= 2 and alpha vs QQQ t >= 2 in both."""
import numpy as np, pandas as pd, yfinance as yf
from lib import stats, alpha
px = yf.download(['QQQ','HYG','IEF'], start='2007-04-01', end='2026-12-12', auto_adjust=True, progress=False)['Close'].dropna()
R = px.pct_change(); idx = px.index; COST = 0.001
me = pd.Series(idx, index=idx).groupby(idx.to_period('M')).transform('max') == idx
ratio = px.HYG / px.IEF
def run(sig):
    s = sig.where(me).ffill().fillna(0).shift(1).fillna(0)
    return s * R.QQQ + (1 - s) * R.IEF - s.diff().abs().fillna(0) * 2 * COST, s
rows = []
cases = {f'HYG/IEF > SMA{n}': (ratio > ratio.rolling(n).mean()).astype(float) for n in (50, 100, 200)}
cases['QQQ > SMA200'] = (px.QQQ > px.QQQ.rolling(200).mean()).astype(float)
for nm, sig in cases.items():
    x, s = run(sig)
    for per, a, b in [('2008-15','2008','2015'), ('2016-26','2016','2026')]:
        rows.append(dict(rule=nm, period=per, **stats(x.loc[a:b]), **alpha(x.loc[a:b], R.QQQ.loc[a:b]), switches_yr=round(s.loc[a:b].diff().abs().sum() / (int(b) - int(a) + 1), 1)))
for per, a, b in [('2008-15','2008','2015'), ('2016-26','2016','2026')]:
    rows.append(dict(rule='QQQ buy & hold', period=per, **stats(R.QQQ.loc[a:b])))
print(pd.DataFrame(rows).to_markdown(index=False))
