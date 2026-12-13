"""Lead-lag (Lo-MacKinlay cross-autocorrelation) - 13 Dec 2026, worker.
Does a big-cap index's return today predict a laggier asset tomorrow, beyond the laggard's own return?
Pairs fixed in advance: SPY->IWM, QQQ->SMH, SPY->EFA, SPY->EEM, SPY->HYG, TLT->LQD, SPY->XLU, QQQ->IWM.
Regression y(t+1) = a + b1 x(t) + b2 y(t). Trade: long/short laggard next day by sign(x(t)-y(t)) if |x-y| > 1 sd,
cost 0.03%/side. Halves 2004-14 / 2015-26."""
import numpy as np, pandas as pd, yfinance as yf
P = [('SPY','IWM'),('QQQ','SMH'),('SPY','EFA'),('SPY','EEM'),('SPY','HYG'),('TLT','LQD'),('SPY','XLU'),('QQQ','IWM')]
syms = sorted({s for p in P for s in p})
r = yf.download(syms, start='2003-06-01', end='2026-12-12', auto_adjust=True, progress=False)['Close'].pct_change()
rows = []
for x, y in P:
    d = pd.DataFrame({'x': r[x], 'y': r[y], 'yn': r[y].shift(-1)}).dropna()
    for per, a, b in [('2004-14', '2004', '2014'), ('2015-26', '2015', '2026')]:
        q = d.loc[a:b]; X = np.column_stack([np.ones(len(q)), q.x, q.y]); beta, *_ = np.linalg.lstsq(X, q.yn, rcond=None)
        e = q.yn - X @ beta; se = np.sqrt(e.var() * np.linalg.inv(X.T @ X).diagonal())
        sp = q.x - q.y; sd = sp.std(); pos = np.sign(sp) * (sp.abs() > sd)
        pnl = pos * q.yn - pos.diff().abs().fillna(0) * 0.0003
        pnl_on = pnl[pos != 0]
        rows.append(dict(pair=f'{x}->{y}', period=per, b_x=round(beta[1], 3), t_x=round(beta[1] / se[1], 2), b_own=round(beta[2], 3),
                         trade_days=int((pos != 0).sum()), bp_per_trade=round(pnl_on.mean() * 1e4, 1), sharpe=round(pnl.mean() / pnl.std() * 252 ** .5, 2)))
o = pd.DataFrame(rows).to_markdown(index=False); print(o)
open('m3_leadlag.md', 'w').write('# Lead-lag between ETFs (13 Dec 2026)\n\n' + __doc__ + '\n\n' + o + '\n')
