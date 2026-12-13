"""IBKR option D started in a high-volatility market (13 Dec 2026, worker): 3-month (63-day) outcomes of the option D
shadow rule (tools/optd_shadow.run, 1,000 EUR fees) by QQQ 21-day vol at the start, vs QQQ buy & hold. 2006-2026."""
import sys, numpy as np, pandas as pd, yfinance as yf
sys.path.insert(0, '../../tools')
import optd_shadow as o
px = yf.download(['QQQ', 'TLT', 'GLD', 'SHY'], start='2004-11-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
r, W, q = o.run(px, start='2006-01-01')
vol = px['QQQ'].pct_change().rolling(21).std() * np.sqrt(252)
idx = r.index; res = []
for s in idx[::5]:
    i = idx.get_loc(s); j = i + 63
    if j >= len(idx): break
    e = (1 + r.iloc[i + 1:j + 1]).cumprod(); qq = (1 + q.iloc[i + 1:j + 1]).cumprod()
    res.append(dict(v=vol.loc[s], ret=e.iloc[-1] - 1, dd=(e / e.cummax() - 1).min(), qret=qq.iloc[-1] - 1, qdd=(qq / qq.cummax() - 1).min()))
R = pd.DataFrame(res); rows = []
for nm, m in [('QQQ vol > 35%', R.v > 0.35), ('25-35%', (R.v > 0.25) & (R.v <= 0.35)), ('< 25%', R.v <= 0.25)]:
    x = R[m]; rows.append(dict(start_state=nm, n=len(x), optD_median_ret=round(x.ret.median() * 100, 1), optD_p10_ret=round(x.ret.quantile(0.1) * 100, 1),
                              optD_median_dd=round(x.dd.median() * 100, 1), QQQ_median_ret=round(x.qret.median() * 100, 1), QQQ_p10_ret=round(x.qret.quantile(0.1) * 100, 1),
                              QQQ_median_dd=round(x.qdd.median() * 100, 1)))
t = pd.DataFrame(rows).to_markdown(index=False); print(t)
open('m7_optd_highvol.md', 'w').write('# Option D started in high volatility (13 Dec 2026)\n\n' + __doc__ + '\n\n' + t + '\n')
