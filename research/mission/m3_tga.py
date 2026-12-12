"""12 Dec 2026 (worker): Treasury cash account (TGA) 'liquidity' timing. Data: Daily Treasury Statement via fiscaldata
(operating_cash_balance; Fed account 2005-21, TGA 2021+). DTS for day t is published ~4 pm on day t+1, so the signal at the
close of day t uses TGA up to t-1. Fixed in advance: dTGA = TGA(t-1) - TGA(t-6) (5-day change). Hold QQQ (or SPY) next day
if dTGA < 0 (Treasury spending cash = liquidity in), else cash. Also the top/bottom tercile of dTGA. Before 2008 the Fed
account was held near 5 bn (TT&L system) -> test from 2009. Periods 2009-17 / 2018-26."""
import pandas as pd, numpy as np, yfinance as yf
from lib import stats, alpha
D = pd.read_csv('/tmp/claude-0/dts.csv')
fra = D[D.account_type == 'Federal Reserve Account'].set_index('record_date').close_today_bal
tga1 = D[D.account_type == 'Treasury General Account (TGA)'].set_index('record_date').close_today_bal
tga2 = D[D.account_type == 'Treasury General Account (TGA) Closing Balance'].set_index('record_date').open_today_bal
T = pd.concat([fra, tga1, tga2]); T.index = pd.to_datetime(T.index); T = T[~T.index.duplicated()].sort_index().astype(float)
T.to_csv('tga_daily.csv')
px = yf.download(['QQQ', 'SPY'], start='2008-06-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']; r = px.pct_change()
Tt = T.reindex(r.index).ffill()
d5 = (Tt.shift(1) - Tt.shift(6))          # known at the close of day t
sig = (d5 < 0).astype(float).shift(1)     # held on day t+1
rows = []
for s in ['QQQ', 'SPY']:
    strat = sig * r[s] - sig.diff().abs() * 0.0003
    for per, a, b in [('2009-17', '2009', '2017'), ('2018-26', '2018', '2026')]:
        x = strat.loc[a:b].dropna(); q = r[s].loc[x.index]
        on, off = q[sig.loc[x.index] == 1], q[sig.loc[x.index] == 0]
        t = (on.mean() - off.mean()) / np.sqrt(on.var() / len(on) + off.var() / len(off))
        rows.append(dict(sym=s, period=per, on_bp=round(on.mean() * 1e4, 1), off_bp=round(off.mean() * 1e4, 1), diff_t=round(t, 2), expo=round(sig.loc[x.index].mean(), 2),
                         **stats(x), bh_sharpe=stats(q)['sharpe']))
R = pd.DataFrame(rows); print(R.to_string())
# terciles of d5
z = pd.DataFrame({'d5': d5.shift(1), 'q': r['QQQ']}).dropna().loc['2009':]
z['ter'] = z.groupby(z.index.year)['d5'].transform(lambda v: pd.qcut(v, 3, labels=False))
ter = z.groupby([z.index.year >= 2018, 'ter']).q.mean().mul(1e4).round(1)
print(ter)
open('m3_tga.md', 'w').write('# TGA liquidity timing (12 Dec 2026)\n\n' + R.to_markdown(index=False) + '\n\nQQQ next-day bp by yearly tercile of the 5-day TGA change (0 = biggest drop) [False = 2009-17, True = 2018-26]:\n\n' + ter.to_frame().to_markdown() + '\n')
