"""12 Dec 2026 (worker): Treasury buybacks (2024+, fiscaldata buybacks_operations) in the long end (10-30Y buckets): does
TLT rise on operation days (Treasury buys long bonds, 1:40-2:00 pm)? Day 0 = close-to-close of the operation day; also -2..-1.
Few events -> only a sign check."""
import pandas as pd, numpy as np, yfinance as yf
B = pd.read_csv('treasury_buybacks.csv', parse_dates=['operation_date'])
L = B[B.maturity_bucket.isin(['20Y to 30Y', '10Y to 20Y', '10Y to 30Y', '7.5Y to 30Y']) & (B.operation_date >= '2024-01-01')]
r = yf.download(['TLT', 'IEF'], start='2023-12-01', end='2026-12-12', auto_adjust=True, progress=False)['Close'].pct_change().dropna()
idx = r.index; out = []
for s in r:
    m0 = pd.Series(False, index=idx); mpre = m0.copy()
    for d in L.operation_date:
        i = idx.searchsorted(d)
        if i < len(idx) and idx[i] == d: m0.iloc[i] = True; mpre.iloc[max(0, i - 2):i] = True
    for nm, m in [('day 0', m0), ('days -2..-1', mpre & ~m0)]:
        x, o = r[s][m], r[s][~(m0 | mpre)]
        t = (x.mean() - o.mean()) / np.sqrt(x.var() / len(x) + o.var() / len(o))
        out.append(dict(sym=s, window=nm, n=len(x), bp=round(x.mean() * 1e4, 1), other_bp=round(o.mean() * 1e4, 1), diff_t=round(t, 2), hit=round((x > 0).mean(), 2)))
D = pd.DataFrame(out); print(D.to_string(), '\nops', len(L))
open('m3_buyback.md', 'w').write('# Treasury long-end buyback days (2024-26) (12 Dec 2026)\n\n' + D.to_markdown(index=False) + f'\n\nlong-end operations: {len(L)}\n')
