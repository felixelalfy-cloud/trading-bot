"""FOMC cycle (Cieslak, Morse & Vissing-Jorgensen 2019, sample 1994-2016): the US equity premium is earned in EVEN weeks of the
FOMC cycle (weeks 0, 2, 4, 6; week 0 = trading days -1..+3 around the scheduled decision, each week = 5 trading days).
(12 Dec 2026, worker). Dates: fomc_dates.csv (scheduled decisions 2005-2026). Out of sample for us: 2017-26 (after the paper).
SPY / QQQ, close-to-close. Pass = even > odd with t >= 2 in 2017-26 (and same sign 2005-16), then a sleeve check."""
import numpy as np, pandas as pd, yfinance as yf
f = pd.to_datetime(pd.read_csv('fomc_dates.csv').date)
px = yf.download(['SPY', 'QQQ'], start='2004-06-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
idx = px.index; pos = pd.Series(np.arange(len(idx)), index=idx)
fp = np.array(sorted(set(idx.searchsorted(x) for x in f if x >= idx[0])))
# trading-day offset from the most recent decision (allowing day -1 to count as week 0 of the NEXT meeting)
k = np.full(len(idx), np.nan)
for p in range(len(idx)):
    nxt = fp[fp >= p]; prv = fp[fp <= p]
    if len(nxt) and nxt[0] - p == 1: k[p] = -1            # day before decision -> week 0
    elif len(prv): k[p] = p - prv[-1]
wk = np.floor((k + 1) / 5)                                  # -1..3 -> 0, 4..8 -> 1, 9..13 -> 2 ...
lab = pd.Series(np.where(np.isnan(wk), np.nan, wk), index=idx)
even = (lab % 2 == 0) & (lab <= 6)
rows = []
for s in ['SPY', 'QQQ']:
    r = px[s].pct_change()
    for per, a, b in [('2005-16 (in paper)', '2005', '2016'), ('2017-26 (after paper)', '2017', '2026')]:
        x = r.loc[a:b].dropna(); e = even.reindex(x.index).fillna(False).astype(bool)
        i, o = x[e], x[~e]; se = np.sqrt(i.var() / len(i) + o.var() / len(o))
        rows.append(dict(sym=s, per=per, even_n=len(i), even_bp=round(i.mean() * 1e4, 1), odd_bp=round(o.mean() * 1e4, 1), diff_t=round((i.mean() - o.mean()) / se, 2),
                         even_sh=round(i.mean() / i.std() * np.sqrt(252), 2), odd_sh=round(o.mean() / o.std() * np.sqrt(252), 2)))
print(pd.DataFrame(rows).to_markdown(index=False))
print('\nBy week of cycle (SPY, bp/day):')
r = px['SPY'].pct_change()
tb = pd.DataFrame({'r': r, 'w': lab}).dropna(); tb['per'] = np.where(tb.index.year <= 2016, '05-16', '17-26')
print((tb[tb.w <= 7].groupby(['per', 'w']).r.mean().unstack(0) * 1e4).round(1).to_markdown())
