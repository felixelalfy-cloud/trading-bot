"""13 Dec 2026 (worker): after a WEAK 30y auction (bid-to-cover below its trailing 12-auction median), do yields keep rising
or reverse over the next 1-5 days? Also: is the pre-auction concession larger before auctions that turn out weak (not tradable,
just mechanism). DGS30, nominal + TIPS 30y, 2006-15 / 2016-26."""
import pandas as pd, numpy as np
A = pd.read_csv('auctions_30y_sizes.csv', parse_dates=['auction_date']).set_index('auction_date')
A['btc'] = pd.to_numeric(A.bid_to_cover_ratio, errors='coerce')
A['weak'] = A.btc < A.groupby('inflation_index_security').btc.transform(lambda s: s.rolling(12, min_periods=6).median().shift(1))
y = pd.to_numeric(pd.read_csv('fred_DGS30.csv', index_col=0, parse_dates=True).iloc[:, 0], errors='coerce').dropna(); ix = y.index
rows = []
for dt, a in A.dropna(subset=['btc']).iterrows():
    i = ix.searchsorted(dt)
    if i >= len(ix) - 6 or ix[i] != dt or i < 5: continue
    rows.append(dict(dt=dt, weak=a.weak, pre=(y.iloc[i] - y.iloc[i - 5]) * 100, post1=(y.iloc[i + 1] - y.iloc[i]) * 100,
                     post3=(y.iloc[i + 3] - y.iloc[i]) * 100, post5=(y.iloc[i + 5] - y.iloc[i]) * 100))
W = pd.DataFrame(rows).set_index('dt'); out = []
for a, b in [('2006', '2015'), ('2016', '2026')]:
    w = W.loc[a:b]
    for col in ['pre', 'post1', 'post3', 'post5']:
        x, z = w[w.weak == True][col], w[w.weak == False][col]
        out.append(dict(period=f'{a}-{b}', what=col, weak_n=len(x), weak_bp=round(x.mean(), 2), strong_bp=round(z.mean(), 2),
                        diff_t=round((x.mean() - z.mean()) / np.sqrt(x.var() / len(x) + z.var() / len(z)), 2)))
D = pd.DataFrame(out); print(D.to_string())
open('m3_auction_btc.md', 'w').write("# 30y auctions: weak vs strong bid-to-cover (13 Dec 2026)\n\n" + D.to_markdown(index=False) + "\n")
