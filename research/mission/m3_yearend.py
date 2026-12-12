"""Year-end seasonals (12 Dec 2026, worker; relevant now). One trade per year -> cheap enough even for the IBKR account.
Windows fixed in advance: SANTA = last 5 trading days of Dec + first 2 of Jan; MIDDEC = first trading day on/after 15 Dec to last day
before/at 15 Jan. Assets SPY, QQQ, IWM, and IWM minus SPY (small-cap January effect). 1994/2000-2025 (ETF history).
Compare with the average return of same-length windows in other months. Pass = mean > 0 with t >= 2 in BOTH halves (pre/post 2010)."""
import numpy as np, pandas as pd, yfinance as yf
px = yf.download(['SPY','QQQ','IWM'], start='1993-01-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
rows = []
def windows(c, kind):
    out = {}
    idx = c.dropna().index
    for y in range(idx[0].year, 2026):
        dec = idx[(idx.year == y) & (idx.month == 12)]; jan = idx[(idx.year == y + 1) & (idx.month == 1)]
        if len(dec) < 10 or len(jan) < 10: continue
        if kind == 'SANTA': a = idx[idx.get_loc(dec[-5]) - 1]; b = jan[1]
        else:
            a0 = dec[dec.day >= 15][0]; a = idx[idx.get_loc(a0) - 1]; b = jan[jan.day <= 15][-1]
        out[y] = (a, b)
    return out
for kind in ['SANTA', 'MIDDEC']:
    for asset in ['SPY','QQQ','IWM','IWM-SPY']:
        syms = ['IWM','SPY'] if asset == 'IWM-SPY' else [asset]
        c = px[syms].dropna()
        w = windows(c[syms[0]], kind)
        rets = {}
        for y, (a, b) in w.items():
            r = c.loc[b] / c.loc[a] - 1
            rets[y] = r['IWM'] - r['SPY'] if asset == 'IWM-SPY' else r[asset]
        s = pd.Series(rets)
        for per, lo, hi in [('to 2009', 0, 2009), ('2010-25', 2010, 2025)]:
            x = s[(s.index >= lo) & (s.index <= hi)]
            rows.append(dict(window=kind, asset=asset, years=per, n=len(x), mean_pct=round(x.mean()*100, 2),
                             t=round(x.mean()/x.std()*np.sqrt(len(x)), 2), hit=round((x > 0).mean()*100)))
df = pd.DataFrame(rows); print(df.to_markdown(index=False))
# baseline: average 7-day and 21-day return of SPY over all windows
r = px['SPY'].dropna()
print(f"\nbaseline SPY any 7 trading days: {((r.shift(-7)/r-1).mean()*100):.2f}%; any 21 days: {((r.shift(-21)/r-1).mean()*100):.2f}%")
