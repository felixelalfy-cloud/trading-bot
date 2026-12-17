"""US presidential cycle (17 Dec 2026, run I). 2027 = year 3 (pre-election year), historically the strongest year. Is that real
enough to act on (e.g. hold more Nasdaq in option D in 2027)? S&P 500 price (^GSPC) calendar-year returns 1928-2025 by cycle year
(1 = post-election ... 4 = election year), split 1928-1975 / 1976-2025; also excess vs T-bills is ignored (same for all years).
Welch t of year-3 vs other years. Pass = t >= 2 in both halves (few observations: ~12 year-3s per half)."""
import os, numpy as np, pandas as pd, yfinance as yf
H = os.path.dirname(os.path.abspath(__file__))
c = yf.download('^GSPC', start='1927-12-01', end='2026-12-17', auto_adjust=True, progress=False)['Close'].squeeze()
y = c.resample('YE').last().pct_change().dropna(); y.index = y.index.year; y = y.loc[1928:2025]
cyc = pd.Series(np.where(y.index % 4 == 0, 4, y.index % 4), index=y.index)  # 2024 election -> 4, 2025 -> 1, 2027 -> 3
rows = []
for per, a, b in [('1928-75', 1928, 1975), ('1976-2025', 1976, 2025), ('all', 1928, 2025)]:
    yy, cc = y.loc[a:b], cyc.loc[a:b]
    r = {'period': per}
    for k in [1, 2, 3, 4]:
        r[f'yr{k}_mean'] = round(yy[cc == k].mean() * 100, 1); r[f'yr{k}_n'] = int((cc == k).sum())
    x3, xo = yy[cc == 3], yy[cc != 3]
    r['yr3_vs_rest_t'] = round((x3.mean() - xo.mean()) / np.sqrt(x3.var() / len(x3) + xo.var() / len(xo)), 2)
    r['yr3_up'] = f'{int((x3 > 0).sum())}/{len(x3)}'
    rows.append(r)
T = pd.DataFrame(rows); o = T.to_markdown(index=False); print(o)
print(y[cyc == 3].loc[1976:].round(3).to_dict())
open(os.path.join(H, 'm3_election_cycle.md'), 'w').write('# US presidential cycle and the S&P 500 (17 Dec 2026, run I)\n\n' + __doc__ + '\n\n' + o +
     '\n\nYear-3 returns since 1976: ' + str({k: round(v * 100, 1) for k, v in y[cyc == 3].loc[1976:].items()}) + '\n')
