"""17 Dec 2026 (worker, run N): municipal bond calendar flows. Munis get coupon/redemption cash on the 1st and 15th and a big
reinvestment season in Jun-Aug (more maturities than new issues). Pre-registered windows on MUB (2008+), also VTEB/HYD/TFI/SHM:
 A last 3 trading days (tme analog), B first 3 trading days, C trading days 13-16 of the month, D June-August hold.
Window returns vs all other days, daily excess mean and Welch t, per period 2008-15 / 2016-26. Cost 0.03%/side for the window
sleeve stats. Pass = sleeve Sharpe >= 0.8 and t >= 2 in BOTH periods."""
import numpy as np, pandas as pd, yfinance as yf
from lib import stats
syms = ['MUB', 'TFI', 'HYD', 'SHM', 'VTEB']
px = yf.download(syms + ['TLT'], start='2007-09-01', end='2026-12-17', auto_adjust=True, progress=False)['Close']
r = px.pct_change()
idx = r.index
ym = idx.to_period('M')
pos = pd.Series(range(len(idx)), index=idx).groupby(ym).cumcount()
rev = pd.Series(range(len(idx)), index=idx)[::-1].groupby(ym[::-1]).cumcount()[::-1]
masks = {'A_last3': (rev <= 2).values, 'B_first3': (pos <= 2).values,
         'C_mid13_16': ((pos >= 9) & (pos <= 12)).values, 'D_JunAug': np.isin(idx.month, [6, 7, 8])}
rows = []
for sym in syms + ['TLT']:
    x = r[sym]
    for name, m in masks.items():
        m = pd.Series(m, index=idx)
        for per, a, b in [('2008-15', '2008', '2015'), ('2016-26', '2016', '2026')]:
            xs, ms = x.loc[a:b].dropna(), m.loc[a:b]
            ms = ms.reindex(xs.index)
            win, oth = xs[ms], xs[~ms]
            if len(win) < 30: continue
            d = win.mean() - oth.mean()
            t = d / np.sqrt(win.var() / len(win) + oth.var() / len(oth))
            # sleeve: hold only in window, pay cost at each entry and exit
            sl = xs.where(ms, 0.0)
            ent = (ms.astype(int).diff() == 1).astype(float)
            sl = sl - 0.0003 * 2 * ent
            s = stats(sl) if name != 'D_JunAug' else stats(xs.where(ms, 0.0))
            rows.append(dict(sym=sym, window=name, period=per, win_bp=round(win.mean() * 1e4, 2), other_bp=round(oth.mean() * 1e4, 2),
                             diff_t=round(t, 2), sleeve_sharpe=s['sharpe'], sleeve_t=s['t']))
D = pd.DataFrame(rows)
print(D.to_string())
# per-year check for any MUB window with t >= 2 in both periods
lines = []
for name, m in masks.items():
    sub = D[(D.sym == 'MUB') & (D.window == name)]
    if len(sub) == 2 and (sub.sleeve_sharpe >= 0.8).all() and (sub.sleeve_t >= 2).all():
        m = pd.Series(m, index=idx)
        yr = r['MUB'].where(m, 0).groupby(idx.year).sum() * 100
        lines.append(f'{name} per year %: ' + ', '.join(f'{y}:{v:.2f}' for y, v in yr.items()))
open('m3_muni_calendar.md', 'w').write('# Municipal bond calendar windows (17 Dec 2026, run N)\n\n' + __doc__ + '\n\n' + D.to_markdown(index=False) +
                                        '\n\n' + '\n'.join(lines) + '\n')
print('\n'.join(lines))
