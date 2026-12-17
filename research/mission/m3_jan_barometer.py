"""17 Dec 2026 (worker, run N): 'first five days of January' barometer on ^GSPC 1950-2026 (timely: next year starts in 2 weeks).
If the first 5 trading days are up, is the rest of the year (day 6 -> year end) better than when they are down? Also vs QQQ 1999+.
Split 1951-87 / 1988-2025."""
import numpy as np, pandas as pd, yfinance as yf
g = yf.download(['^GSPC'], start='1950-01-01', end='2026-12-17', auto_adjust=True, progress=False)['Close'].squeeze()
rows = []
for y in range(1951, 2026):
    s = g.loc[str(y)]
    if len(s) < 200: continue
    prev = g.loc[:f'{y-1}-12-31'].iloc[-1]
    f5 = s.iloc[4] / prev - 1; rest = s.iloc[-1] / s.iloc[4] - 1
    rows.append(dict(year=y, f5=f5, rest=rest))
D = pd.DataFrame(rows)
out = []
for per, a, b in [('1951-87', 1951, 1987), ('1988-2025', 1988, 2025)]:
    x = D[(D.year >= a) & (D.year <= b)]
    up, dn = x[x.f5 > 0].rest, x[x.f5 <= 0].rest
    t = (up.mean() - dn.mean()) / np.sqrt(up.var() / len(up) + dn.var() / len(dn))
    out.append(dict(period=per, n_up=len(up), rest_if_up_pct=round(up.mean() * 100, 1), n_down=len(dn), rest_if_down_pct=round(dn.mean() * 100, 1), diff_t=round(t, 2),
                    down_years_after_up=round((up < 0).mean(), 2), down_years_after_down=round((dn < 0).mean(), 2)))
T = pd.DataFrame(out); print(T.to_string())
open('m3_jan_barometer.md', 'w').write('# First-five-days-of-January barometer (17 Dec 2026, run N)\n\n' + __doc__ + '\n\n' + T.to_markdown(index=False) + '\n')
