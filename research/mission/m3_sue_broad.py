"""17 Dec 2026 (worker, run N): classic earnings-surprise drift (SUE/PEAD without the gap rule) on a BROAD universe.
NEW data: Nasdaq earnings calendar history (earn_fetch.py -> /tmp/claude-0/earn, 2010-26: EPS, consensus, % surprise, # estimates).
Universe fixed in advance: releases with >= 5 analyst estimates, |consensus EPS| >= $0.05, price >= $5 and 20d median dollar volume
>= $10M at entry (point-in-time, from yfinance). Entry at the close of the trading day AFTER the release date (reaction day for
after-hours reports, one day late for pre-market ones = conservative); hold 60 trading days. Groups: BEAT sp >= +10%, MISS sp <= -10%,
INLINE otherwise. Returns in excess of SPY; t clustered by entry month. Long-short BEAT-MISS also shown. Cost 0.10%/side.
Pass for a paper sleeve = BEAT excess > 0 with t >= 2 in BOTH 2011-18 and 2019-26 (net of cost) and it adds to the live PEAD (overlap check).
Survivorship: symbols without Yahoo data (delisted) drop out -> MISS group looks better than reality."""
import glob, os, re, warnings, numpy as np, pandas as pd, yfinance as yf
warnings.filterwarnings('ignore')
H = os.path.dirname(os.path.abspath(__file__))
E = pd.concat([pd.read_csv(f) for f in sorted(glob.glob('/tmp/claude-0/earn/*.csv'))])
def money(x):
    if not isinstance(x, str): return np.nan
    neg = '(' in x; v = re.sub(r'[^\d.]', '', x)
    return (-1 if neg else 1) * float(v) if v else np.nan
E['epsv'], E['fcv'] = E.eps.map(money), E.fc.map(money)
E['spv'] = pd.to_numeric(E.sp, errors='coerce'); E['nv'] = pd.to_numeric(E.n, errors='coerce')
E['date'] = pd.to_datetime(E.date)
E = E[(E.nv >= 5) & (E.fcv.abs() >= 0.05) & E.spv.notna() & E.sym.astype(str).str.match(r'^[A-Z]{1,5}$')].drop_duplicates(['sym', 'date'])
E = E[E.date >= '2010-06-01']
print('events', len(E), 'symbols', E.sym.nunique())
cache = '/tmp/claude-0/earn/px.pkl'
if os.path.exists(cache): P = pd.read_pickle(cache)
else:
    syms = sorted(E.sym.unique()); parts = []
    for i in range(0, len(syms), 200):
        d = yf.download(syms[i:i + 200], start='2010-01-01', end='2026-12-17', auto_adjust=True, progress=False, threads=True)
        parts.append(pd.concat({'C': d['Close'], 'V': d['Volume']}, axis=1))
        print('dl', i, flush=True)
    s = yf.download(['SPY'], start='2010-01-01', end='2026-12-17', auto_adjust=True, progress=False)
    parts.append(pd.concat({'C': s['Close'], 'V': s['Volume']}, axis=1))
    P = pd.concat(parts, axis=1); P = P.loc[:, ~P.columns.duplicated()]; P.to_pickle(cache)
C, V = P['C'], P['V']
idx = C.index; spy = C['SPY']
DV = (C * V).rolling(20, min_periods=15).median()
rows = []
for r in E.itertuples():
    s = r.sym
    if s not in C.columns: continue
    j = idx.searchsorted(r.date) + 1          # trading day after the release date
    if j + 60 >= len(idx): continue
    p0, p1 = C[s].iloc[j], C[s].iloc[j + 60]
    if not (p0 >= 5) or np.isnan(p1) or not (DV[s].iloc[j - 1] >= 1e7): continue
    rows.append(dict(sym=s, d=idx[j], sp=r.spv, ex=(p1 / p0 - 1) - (spy.iloc[j + 60] / spy.iloc[j] - 1)))
X = pd.DataFrame(rows); X['m'] = X.d.dt.to_period('M')
X['grp'] = np.where(X.sp >= 10, 'BEAT', np.where(X.sp <= -10, 'MISS', 'INLINE'))
print('events with prices', len(X))
def clus(x, g):
    m = x.groupby(g).mean(); return round(x.mean() * 100, 2), round(m.mean() / m.std() * len(m) ** .5, 2)
out = []
for per, a, b in [('2011-18', '2011', '2018'), ('2019-26', '2019', '2026'), ('2022-26', '2022', '2026')]:
    x = X[(X.d >= a) & (X.d <= b + '-12-31')]
    row = dict(period=per, n=len(x))
    for gname in ['BEAT', 'INLINE', 'MISS']:
        y = x[x.grp == gname]; mu, t = clus(y.ex - 0.002, y.m); row[gname + '_net%'] = mu; row[gname + '_t'] = t; row[gname + '_n'] = len(y)
    bm = x[x.grp == 'BEAT'].groupby('m').ex.mean() - x[x.grp == 'MISS'].groupby('m').ex.mean(); bm = bm.dropna()
    row['BEAT-MISS%'] = round(bm.mean() * 100, 2); row['BM_t'] = round(bm.mean() / bm.std() * len(bm) ** .5, 2)
    out.append(row)
T = pd.DataFrame(out); print(T.to_string())
# deciles of surprise per period (sanity: monotone?)
dec = []
for per, a, b in [('2011-18', '2011', '2018'), ('2019-26', '2019', '2026')]:
    x = X[(X.d >= a) & (X.d <= b + '-12-31')].copy(); x['q'] = pd.qcut(x.sp.rank(method='first'), 10, labels=False) + 1
    dec.append(x.groupby('q').ex.mean().mul(100).round(2).rename(per))
Dq = pd.concat(dec, axis=1); print(Dq.to_string())
yr = X[X.grp == 'BEAT'].groupby(X.d.dt.year).ex.mean().mul(100).round(2)
open(os.path.join(H, 'm3_sue_broad.md'), 'w').write('# Earnings-surprise drift on a broad universe (17 Dec 2026, run N)\n\n' + __doc__ + '\n\n' + T.to_markdown(index=False)
    + '\n\n## 60-day excess by surprise decile (gross %)\n\n' + Dq.to_markdown() + '\n\nBEAT excess per year (gross %): ' + ', '.join(f'{k}:{v}' for k, v in yr.items()) + '\n')
