"""tme per window 2010-2026 (17 Dec 2026, run I): VGLT long from the close of the 4th-last trading day to the close of the last trading day
of each month (live rule). Mean, median, hit rate per era - same view as m3_auct_recent.md, so the scorecard can say what a normal
run of windows looks like."""
import os, numpy as np, pandas as pd, yfinance as yf
H = os.path.dirname(os.path.abspath(__file__))
c = yf.download('VGLT', start='2009-12-01', end='2026-12-17', auto_adjust=True, progress=False)['Close'].squeeze()
idx = c.index; rows = []
for (y, m), g in pd.Series(idx, index=idx).groupby([idx.year, idx.month]):
    if len(g) < 5 or (y == 2026 and m == 12): continue
    e, x = g.iloc[-4], g.iloc[-1]
    rows.append(dict(year=y, month=m, bp=(c[x] / c[e] - 1) * 1e4))
D = pd.DataFrame(rows)
blocks = []
for a, b in [(2010, 2015), (2016, 2021), (2022, 2026), (2025, 2026)]:
    x = D[(D.year >= a) & (D.year <= b)].bp
    blocks.append(f'- {a}-{b}: n {len(x)}, mean {x.mean():+.1f} bp (t {x.mean() / (x.std() / np.sqrt(len(x))):+.2f}), median {x.median():+.1f}, hit {(x > 0).mean():.0%}, worst {x.min():+.0f}, best {x.max():+.0f}')
g = D.groupby('year').bp.agg(['size', 'mean', 'median', lambda s: (s > 0).mean()]).round(1); g.columns = ['n', 'mean_bp', 'median_bp', 'hit']
txt = '# tme per window 2010-2026 (17 Dec 2026, run I)\n\n' + __doc__ + '\n\n' + g.to_markdown() + '\n\n' + '\n'.join(blocks) + '\n'
print(txt); open(os.path.join(H, 'm3_tme_windows.md'), 'w').write(txt)
