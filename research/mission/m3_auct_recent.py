"""auct forward-style check (17 Dec 2026, run I): pre-auction short SPTL (close of day -5 -> close of auction day) for every 30y
bond/TIPS auction, per year 2016-2026 incl. Nov+Dec 2026 (research/brute/auctions_30y.json). Is the sleeve fading like tme?
Also median and hit rate (one big loss can dominate a sum)."""
import os, json, numpy as np, pandas as pd, yfinance as yf
H = os.path.dirname(os.path.abspath(__file__))
d = pd.to_datetime(pd.read_csv(os.path.join(H, 'auction_dates_30y.csv')).iloc[:, 0])
j = pd.to_datetime(json.load(open(os.path.join(H, '../brute/auctions_30y.json')))['dates'])
ds = sorted(set(d) | set(j)); ds = [x for x in ds if pd.Timestamp('2010-01-01') <= x <= pd.Timestamp('2026-12-16')]
px = yf.download(['SPTL', 'TLT'], start='2009-10-01', end='2026-12-17', auto_adjust=True, progress=False)['Close']
rows = []
for a in ds:
    if a not in px.index: continue
    i = px.index.get_loc(a)
    rows.append(dict(date=a, year=a.year, sptl_short_bp=-(px.SPTL.iloc[i] / px.SPTL.iloc[i - 5] - 1) * 1e4, tlt_short_bp=-(px.TLT.iloc[i] / px.TLT.iloc[i - 5] - 1) * 1e4))
D = pd.DataFrame(rows)
g = D.groupby('year').agg(n=('sptl_short_bp', 'size'), mean_bp=('sptl_short_bp', 'mean'), median_bp=('sptl_short_bp', 'median'),
                          hit=('sptl_short_bp', lambda x: (x > 0).mean()), sum_bp=('sptl_short_bp', 'sum')).round(1)
o = g.to_markdown(); print(o)
blocks = []
for a, b in [('2010', '2015'), ('2016', '2021'), ('2022', '2026'), ('2025', '2026')]:
    x = D[(D.year >= int(a)) & (D.year <= int(b))].sptl_short_bp
    blocks.append(f'- {a}-{b}: n {len(x)}, mean {x.mean():+.1f} bp (t {x.mean() / (x.std() / np.sqrt(len(x))):+.2f}), median {x.median():+.1f}, hit {(x > 0).mean():.0%}')
print('\n'.join(blocks)); print(D.tail(4).to_string())
open(os.path.join(H, 'm3_auct_recent.md'), 'w').write('# auct per year 2010-2026 (17 Dec 2026, run I)\n\n' + __doc__ + '\n\n' + o + '\n\n' + '\n'.join(blocks) + '\n')
