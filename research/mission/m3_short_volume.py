"""FINRA daily short-sale volume as a signal (12 Dec 2026, worker). Data: finra_shvol_fetch.py (Aug 2018 - Dec 2026, 425 large caps
+ ETFs). SVR = ShortVolume / TotalVolume. Literature (Diether-Lee-Werner 2009, Boehmer et al.): high short volume predicts lower
returns over the next days/week. Rule fixed in advance:
 A) cross-section, weekly: z = (5-day mean SVR - 250-day mean) / 250-day sd per stock at Friday close; next week's return
    (Fri->Fri close) of the lowest-z quintile minus the highest-z quintile, equal weight; Fama-MacBeth style t over weeks.
 B) MRD timing: on QQQ/SMH/XLK MRD signal days, next-day return when the day's SVR z (vs 250d) is high (> 1) vs not.
Periods 2019-22 / 2023-26. Pass = same sign t >= 2 both and spread > costs (2 x 0.03% x weekly turnover)."""
import json, numpy as np, pandas as pd, yfinance as yf
d = pd.read_csv('/tmp/claude-0/finra_shvol.csv.gz'); d['Date'] = pd.to_datetime(d.Date.astype(str))
d = d.groupby(['Date', 'Symbol'])[['ShortVolume', 'TotalVolume']].sum().reset_index()
svr = (d.ShortVolume / d.TotalVolume).groupby([d.Date, d.Symbol]).first().unstack()
syms = [s for s in svr.columns if s not in ('QQQ', 'SPY', 'SMH', 'XLK', 'IWM', 'TLT', 'GLD')]
px = yf.download(list(svr.columns), start='2018-07-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
P = yf.download(['QQQ', 'SMH', 'XLK'], start='2017-06-01', end='2026-12-12', auto_adjust=True, progress=False)
svr = svr.reindex(px.index)
z5 = (svr.rolling(5).mean() - svr.rolling(250, min_periods=200).mean()) / svr.rolling(250, min_periods=200).std()
fri = px.index[px.index.weekday == 4]
rows = []
for i in range(len(fri) - 1):
    a, b = fri[i], fri[i + 1]
    z = z5.loc[a, syms].dropna(); r = (px.loc[b, z.index] / px.loc[a, z.index] - 1).dropna(); z = z[r.index]
    if len(z) < 100: continue
    q = pd.qcut(z, 5, labels=False)
    rows.append(dict(day=a, spread=r[q == 0].mean() - r[q == 4].mean(), ic=np.corrcoef(z.rank(), r.rank())[0, 1]))
W = pd.DataFrame(rows).set_index('day'); out = []
for per, a, b in [('2019-22', '2019', '2022'), ('2023-26', '2023', '2026')]:
    x = W.loc[a:b]
    out.append(dict(test='A low-z minus high-z quintile, next week', per=per, weeks=len(x), mean_bp=round(x.spread.mean() * 1e4, 1),
                    t=round(x.spread.mean() / x.spread.std() * np.sqrt(len(x)), 2), rank_ic=round(x.ic.mean(), 3), ic_t=round(x.ic.mean() / x.ic.std() * np.sqrt(len(x)), 2)))
def rsi2(c):
    dd = c.diff(); up = dd.clip(lower=0).ewm(alpha=0.5).mean(); dn = (-dd.clip(upper=0)).ewm(alpha=0.5).mean(); return 100 - 100 / (1 + up / dn)
zz = (svr - svr.rolling(250, min_periods=200).mean()) / svr.rolling(250, min_periods=200).std()
for s in ['QQQ', 'SMH', 'XLK']:
    c, H, L = P['Close'][s], P['High'][s], P['Low'][s]; ibs = (c - L) / (H - L)
    sig = (ibs < 0.3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean())); nxt = c.shift(-1) / c - 1
    x = pd.DataFrame({'sig': sig, 'n': nxt, 'z': zz[s].reindex(c.index)}).dropna(); x = x[x.sig]
    for per, a, b in [('2019-22', '2019', '2022'), ('2023-26', '2023', '2026')]:
        y = x.loc[a:b]; h, o = y[y.z > 1].n, y[y.z <= 1].n
        out.append(dict(test=f'B MRD {s}: next day if short-vol z > 1 vs not', per=per, weeks=len(h), mean_bp=round((h.mean() - o.mean()) * 1e4, 1),
                        t=round((h.mean() - o.mean()) / np.sqrt(h.var() / len(h) + o.var() / len(o)), 2)))
print(pd.DataFrame(out).to_markdown(index=False))
