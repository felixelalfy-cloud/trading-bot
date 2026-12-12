"""13 Dec 2026 (worker, M7): can a stop or a volatility skip cut the path risk of the yield-futures legs without killing the edge?
Daily closes (FRED), 1 contract, 3.7 USD per round trip. Stop: exit at the close when trade mark-to-market <= -S USD (checked daily;
real stop would be intraday, so this is a rough guide). Vol skip: skip the trade if the 20-day sd of daily yield changes on entry
day is above its trailing 1-year 80th percentile. Judged per half: 2006-15 / 2016-26."""
import pandas as pd, numpy as np
def fred(n):
    s = pd.read_csv(f'fred_{n}.csv', index_col=0, parse_dates=True).iloc[:, 0]; return pd.to_numeric(s, errors='coerce').dropna()
A = pd.to_datetime(pd.read_csv('auction_dates_30y.csv').date)
def windows(kind, idx):
    out = []
    if kind == 'auct':
        for a in A[A >= '2006-02-01']:
            i = idx.searchsorted(a)
            if i < len(idx) and idx[i] == a and i >= 5: out.append((i - 5, i, 1))
    else:
        for _, d in pd.Series(idx, idx).groupby([idx.year, idx.month]):
            if len(d) >= 6: out.append((idx.get_loc(d.iloc[-4]), idx.get_loc(d.iloc[-1]), -1))
    return out
rows = []
for kind, n in [('tme', 'DGS5'), ('auct', 'DGS30')]:
    y = fred(n); y = y[y.index >= '2005-01-01']; idx = y.index; d = y.diff() * 100
    vol = d.rolling(20).std(); thr = vol.rolling(252).quantile(0.8)
    W = [w for w in windows(kind, idx) if idx[w[0]] >= pd.Timestamp('2006-01-01')]
    for rule, S in [('none', None), ('stop -60', 60), ('stop -100', 100), ('stop -150', 150), ('vol skip', 'v')]:
        res = []; daily = pd.Series(0.0, idx)
        for e, x, sg in W:
            if S == 'v' and vol.iloc[e] > thr.iloc[e]: continue
            mtm = 0.0
            for t in range(e + 1, x + 1):
                pl = sg * d.iloc[t] * 10; mtm += pl; daily.iloc[t] += pl
                if S not in (None, 'v') and mtm <= -S: break
            daily.iloc[e + 1] -= 3.7; res.append((idx[e], mtm - 3.7))
        R = pd.DataFrame(res, columns=['dt', 'pnl']).set_index('dt')
        eq = 1150 + daily.loc['2006':].cumsum(); dd = (eq - eq.cummax()).min()
        r = dict(leg=f'{kind} {n}', rule=rule, trades=len(R))
        for a, b in [('2006', '2015'), ('2016', '2026')]:
            p = daily.loc[a:b]; r[f'usd_yr_{a[2:]}-{b[2:]}'] = round(p.sum() / (len(p) / 252)); r[f'sharpe_{a[2:]}'] = round(p.mean() / p.std() * np.sqrt(252), 2)
        r['max_dd'] = round(dd); r['worst_trade'] = round(R.pnl.min()); rows.append(r)
D = pd.DataFrame(rows); print(D.to_string())
open('m7_path_stops.md', 'w').write("# M7: stops / vol skip on yield-futures legs, 1 contract, 2006-26 (13 Dec 2026)\n\n" + D.to_markdown(index=False) +
  "\n\nDaily-close stop (real intraday stops fill worse on gaps). Keep a rule only if it helps Sharpe in BOTH halves and cuts max DD.\n")
