"""17 Dec 2026 (worker, run N): IPO lock-up expiry (Field & Hanka 2001: insiders may sell after ~180 days -> price falls around it).
NEW data: Nasdaq IPO calendar (ipo_priced.csv, 2008-2026). Universe fixed in advance: operating-company IPOs (no SPACs / units /
'Acquisition' / warrants), offer >= $100M, offer price >= $5. Lock-up expiry assumed = priced date + 180 calendar days -> first
trading day on/after (most US lock-ups are 180 days; some differ -> noise dilutes, does not bias the sign).
Event returns vs IWM (small-cap beta-1 proxy): window A = close of day -5 to close of day 0 (expiry day), B = day -1 to +1,
C = day 0 to +5 (post). Prices: yfinance adjusted closes (delisted IPOs missing -> failed firms missing, which biases AGAINST
a short). Pass for a paper SHORT sleeve: window A mean excess <= -1% with clustered-by-month t <= -2 in BOTH 2010-17 and 2018-26,
after 0.10%/side, and enough events (>= 20/yr)."""
import os, re, warnings, numpy as np, pandas as pd, yfinance as yf
warnings.filterwarnings('ignore')
H = os.path.dirname(os.path.abspath(__file__))
D = pd.read_csv(os.path.join(H, 'ipo_priced.csv'))
D['date'] = pd.to_datetime(D.pricedDate, errors='coerce')
D['amt'] = pd.to_numeric(D.dollarValueOfSharesOffered.astype(str).str.replace(r'[$,]', '', regex=True), errors='coerce')
D['px'] = pd.to_numeric(D.proposedSharePrice, errors='coerce')
D['sym'] = D.proposedTickerSymbol.astype(str).str.strip()
bad = D.companyName.str.contains(r'acquisition|capital corp|spac|blank check|merger', case=False, na=False) | D.sym.str.match(r'.*[UW]$') & D.px.eq(10)
U = D[~bad & (D.amt >= 100e6) & (D.px >= 5) & D.date.notna() & D.sym.str.match(r'^[A-Z]{1,5}$')].drop_duplicates('sym')
U = U[U.date >= '2009-06-01']
print('events', len(U))
cache = '/tmp/claude-0/ipo/px.pkl'
if os.path.exists(cache): C = pd.read_pickle(cache)
else:
    syms = sorted(U.sym.unique()); parts = []
    for i in range(0, len(syms), 150):
        parts.append(yf.download(syms[i:i + 150], start='2009-06-01', end='2026-12-17', auto_adjust=True, progress=False, threads=True)['Close'])
    parts.append(yf.download(['IWM', 'SPY'], start='2009-06-01', end='2026-12-17', auto_adjust=True, progress=False)['Close'])
    C = pd.concat(parts, axis=1); C = C.loc[:, ~C.columns.duplicated()]; C.to_pickle(cache)
idx = C.index
rows = []
for _, r in U.iterrows():
    s = r.sym
    if s not in C.columns: continue
    exp = r.date + pd.Timedelta(days=180)
    j = idx.searchsorted(exp)
    if j + 5 >= len(idx) or j - 5 < 0: continue
    p = C[s]; b = C['IWM']
    # the stock must trade from ~day -30 (avoid ticker reuse / wrong series)
    if p.iloc[j - 30:j + 6].isna().any(): continue
    if p.loc[:r.date + pd.Timedelta(days=10)].dropna().empty: continue   # series must start near the IPO
    first = p.dropna().index[0]
    if abs((first - r.date).days) > 10: continue
    def ex(a, bb): return (p.iloc[j + bb] / p.iloc[j + a] - 1) - (b.iloc[j + bb] / b.iloc[j + a] - 1)
    rows.append(dict(sym=s, ipo=r.date, exp=idx[j], A=ex(-5, 0), B=ex(-1, 1), C=ex(0, 5), run=p.iloc[j - 5] / p.dropna().iloc[0] - 1))
E = pd.DataFrame(rows)
E['ym'] = E.exp.dt.to_period('M')
print('events with prices', len(E))
def clus(x, g):
    m = x.groupby(g).mean(); return x.mean(), m.mean() / m.std() * len(m) ** .5
out = []
for per, a, b in [('2010-17', '2010', '2017'), ('2018-26', '2018', '2026'), ('2021-26', '2021', '2026')]:
    e = E[(E.exp >= a) & (E.exp <= b + '-12-31')]
    row = dict(period=per, n=len(e), per_yr=round(len(e) / (int(b) - int(a) + 1), 0))
    for w in 'ABC':
        mu, t = clus(e[w], e.ym); row[w + '_pct'] = round(mu * 100, 2); row[w + '_t'] = round(t, 2)
    row['A_short_net_pct'] = round(-(e.A.mean() * 100) - 0.2, 2)
    row['A_hit_down'] = round((e.A < 0).mean(), 2)
    out.append(row)
T = pd.DataFrame(out); print(T.to_string())
# split by pre-expiry run-up (winners have more insider selling pressure)
sp = []
for per, a, b in [('2010-17', '2010', '2017'), ('2018-26', '2018', '2026')]:
    e = E[(E.exp >= a) & (E.exp <= b + '-12-31')]
    for lab, m in [('run-up > 0', e.run > 0), ('run-up <= 0', e.run <= 0)]:
        mu, t = clus(e[m].A, e[m].ym); sp.append(dict(period=per, group=lab, n=int(m.sum()), A_pct=round(mu * 100, 2), A_t=round(t, 2)))
S = pd.DataFrame(sp); print(S.to_string())
yr = E.groupby(E.exp.dt.year).A.agg(['mean', 'count']); yr['mean'] = (yr['mean'] * 100).round(2)
open(os.path.join(H, 'm3_ipo_lockup.md'), 'w').write('# IPO lock-up expiry event study (17 Dec 2026, run N)\n\n' + __doc__ + '\n\n' + T.to_markdown(index=False)
    + '\n\n## By run-up since IPO\n\n' + S.to_markdown(index=False) + '\n\n## Window A per year (mean %, n)\n\n' + yr.to_markdown() + '\n')
