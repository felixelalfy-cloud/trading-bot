"""13 Dec 2026 (worker): post-auction rebound for 30y auctions - do yields FALL after the auction (concession unwinds)?
30y yield change (FRED DGS30, 1979-2026) over days +1..+k after the auction-day close, vs all other k-day changes.
Then TLT (2003-26) long for +1..+k as an add-on sleeve, cost 0.03%/side. Periods split; pass needs the same sign in every period."""
import pandas as pd, numpy as np, yfinance as yf
y = pd.to_numeric(pd.read_csv('fred_DGS30.csv', index_col=0, parse_dates=True).iloc[:, 0], errors='coerce').dropna()
A = pd.to_datetime(pd.read_csv('auction_dates_30y.csv').date)
rows = []
for k in [1, 2, 3, 5]:
    ch = (y.shift(-k) - y) * 100   # change from close t to close t+k
    on = pd.Series(False, y.index)
    for a in A:
        if a in on.index: on.loc[a] = True
    for a, b in [('1979', '2001'), ('2006', '2012'), ('2013', '2019'), ('2020', '2026')]:
        c = ch.loc[a:b].dropna(); o = on.reindex(c.index)
        x, z = c[o], c[~o]
        t = (x.mean() - z.mean()) / np.sqrt(x.var() / len(x) + z.var() / len(z))
        rows.append(dict(k=k, period=f'{a}-{b}', n=len(x), post_bp=round(x.mean(), 2), other_bp=round(z.mean(), 2), t=round(t, 2)))
D = pd.DataFrame(rows); print(D.to_string())
# TLT tradable check
p = yf.download('TLT', start='2003-01-01', auto_adjust=True, progress=False)['Close'].squeeze()
r = p.pct_change()
out = []
for k in [1, 2, 3]:
    pos = pd.Series(0.0, r.index)
    for a in A[A >= '2003-01-01']:
        i = r.index.searchsorted(a)
        if i < len(r) and r.index[i] == a: pos.iloc[i + 1:i + 1 + k] = 1
    net = pos * r - pos.diff().abs().fillna(0) * 0.0003
    for a, b in [('2006', '2012'), ('2013', '2019'), ('2020', '2026')]:
        n = net.loc[a:b]; ins = n[pos.loc[a:b] > 0]
        out.append(dict(k=k, period=f'{a}-{b}', days=len(ins), mean_bp=round(ins.mean() * 1e4, 1), t=round(ins.mean() / ins.std() * np.sqrt(len(ins)), 2),
                        pct_yr=round(n.sum() / (len(n) / 252) * 100, 2)))
T = pd.DataFrame(out); print(T.to_string())
open('m3_post_auction.md', 'w').write("# Post-auction rebound, 30y auctions (13 Dec 2026)\n\n## 30y yield change after the auction close vs other days (bp)\n\n" +
    D.to_markdown(index=False) + "\n\n## TLT long days +1..+k after the auction, net 0.03%/side\n\n" + T.to_markdown(index=False) + "\n")
