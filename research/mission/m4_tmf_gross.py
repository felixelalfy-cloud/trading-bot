"""[variant file m4_tmf_gross.py] Bond-calendar legs via 3x TMF (1/3 the gross for the same exposure) under the 1.9x cap. Base: 1.9x gross cap on the long history 2006-2026 (13 Dec 2026, worker). Reference rules from closes (as m4_replay.py, which
matches the live code 100%): mrd QQQ/SMH/XLK 1/3 each, rot TLT/IAU 0.5 (IAU from 2005), tme VGLT->TLT proxy 0.5, auct SPTL->TLT
proxy -0.5, PEAD from the event files (live 107 all events + wide strong, gap>=5 held surprise>0, max 5, 40 trading days,
10%/5%). Policies: live (held keep size, new entries shrunk in config order), rot+tme+auct 0.35, MRD reserve 1.0, no cap.
Halves 2006-15 / 2016-26. A change needs +0.05 Sharpe in BOTH halves."""
import os, numpy as np, pandas as pd, yfinance as yf
cache = '/tmp/claude-0/long_px.pkl'
ev = pd.concat([pd.read_csv('pead_events.csv', parse_dates=['day']).assign(src='live'), pd.read_csv('pead_events_wide.csv', parse_dates=['day']).assign(src='wide')])
ev = ev[(ev.gap >= 5) & ev.held & (ev.surprise > 0)].copy(); ev['strong'] = (ev.gap >= 10) | (ev.surprise >= 10)
ev = ev[(ev.src == 'live') | ev.strong]; ev = ev[ev.day >= '2006-01-01']
core = ['QQQ', 'SMH', 'XLK', 'TLT', 'IAU']
if os.path.exists(cache): raw = pd.read_pickle(cache)
else:
    raw = yf.download(sorted(set(ev.sym)) + core, start='2004-06-01', end='2026-12-12', auto_adjust=False, progress=False, threads=True); raw.to_pickle(cache)
C, H, L, A = raw['Close'], raw['High'], raw['Low'], raw['Adj Close']
idx = C['QQQ'].dropna().index; idx = idx[idx >= '2006-01-03']; days = list(idx)
T = pd.DataFrame(0.0, index=idx, columns=sorted(set(core) | set(ev.sym) | {'TLTs', 'TLTm'}))   # TLTs = auct short proxy column
for s in ('QQQ', 'SMH', 'XLK'):
    c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]); d = c.diff()
    rsi = 100 - 100 / (1 + d.clip(lower=0).ewm(alpha=0.5).mean() / (-d.clip(upper=0)).ewm(alpha=0.5).mean())
    T[s] = (((ibs < 0.3) | ((rsi < 20) & (c > c.rolling(200).mean()))).reindex(idx).fillna(False)) / 3
mom = (A[['TLT', 'IAU']] / A[['TLT', 'IAU']].shift(126) - 1).reindex(idx); hold = None
for k, D in enumerate(days):
    if hold: T.loc[D, hold] += 0.5
    if k + 1 == len(days) or days[k + 1].month != D.month:
        m = mom.loc[D].dropna()
        if len(m): b = m.idxmax(); hold = b if m[b] > 0 else None
        T.loc[D, ['TLT', 'IAU']] = 0.0
        if hold: T.loc[D, hold] = 0.5
ym = pd.Series(idx.to_period('M'), index=idx); pos_in_m = ym.groupby(ym).cumcount(ascending=False)  # 0 = last day
tme = (pos_in_m >= 1) & (pos_in_m <= 3)
auct = [pd.Timestamp(x) for x in pd.read_csv('auction_dates_30y.csv')['date']]
ash = pd.Series(False, index=idx)
for a in auct:
    if a in idx:
        j = days.index(a)
        if j >= 5: ash.iloc[j - 5:j] = True
T['TLTm'] = tme * 0.5
T['TLTs'] = -0.5 * ash
open_until = []
pos = {d: i for i, d in enumerate(days)}
for r in ev.sort_values(['day', 'strong'], ascending=[True, False]).itertuples():
    if r.day not in pos: continue
    i = pos[r.day]; open_until = [u for u in open_until if u > i]
    if len(open_until) >= 5: continue
    open_until.append(i + 40); T.iloc[i:min(i + 40, len(days)), T.columns.get_loc(r.sym)] += 0.10 if r.strong else 0.05
Ax = A.copy(); Ax['TLTs'] = A['TLT']; Ax['TLTm'] = A['TLT']
R = Ax.reindex(index=idx, columns=T.columns).pct_change().shift(-1).fillna(0.0)
sleeve_of = lambda s: 'mrd' if s in ('QQQ', 'SMH', 'XLK') else 'rot' if s in ('TLT', 'IAU') else 'auct' if s == 'TLTs' else 'tme' if s == 'TLTm' else 'pead'
order = {'mrd': 0, 'pead': 1, 'rot': 2, 'tme': 3, 'auct': 4}
def run(target, cap, reserve=0.0, gf=None):
    tv = target.values; act = np.zeros_like(tv); prev = np.zeros(tv.shape[1]); sl = np.array([order[sleeve_of(c)] for c in target.columns])
    mcol = sl == 0; ordr = np.argsort(sl, kind='stable')
    f = np.array([(gf or {}).get(sleeve_of(c), 1.0) for c in target.columns])
    for i in range(len(tv)):
        t = tv[i]; a = np.where((t != 0) & (prev != 0) & (np.sign(t) == np.sign(prev)), prev, 0.0)
        new = [j for j in ordr if t[j] != 0 and a[j] == 0]
        for j in new:
            room = cap - (np.abs(a) * f).sum()
            if sl[j] != 0: room -= max(0.0, reserve - np.abs(a[mcol]).sum())
            a[j] = np.sign(t[j]) * min(abs(t[j]), max(room, 0) / f[j])
        act[i] = a; prev = a
    return pd.DataFrame(act, index=target.index, columns=target.columns)
def stats(W, a, b):
    c = W.diff().abs().fillna(W.abs()) * 0.0003; x = (W * R - c).sum(axis=1).loc[a:b]
    return round(((1 + x).prod() ** (252 / len(x)) - 1) * 100, 1), round(x.mean() / x.std() * np.sqrt(252), 2), round(((1 + x).cumprod() / (1 + x).cumprod().cummax() - 1).min() * 100, 1)
def scale(W, f):
    W = W.copy()
    for k in W.columns:
        if sleeve_of(k) in f: W[k] *= f[sleeve_of(k)]
    return W
# tme shares the TLT column with rot: split for scaling
rows = []
for nm, W in [('no cap', T), ('live: cap 1.9 (VGLT/SPTL 1x)', run(T, 1.9)), ('tme via TMF (1/3 gross)', run(T, 1.9, gf={'tme': 1/3})),
              ('tme+auct via TMF (1/3 gross)', run(T, 1.9, gf={'tme': 1/3, 'auct': 1/3})), ('tme+auct via TMF, 0.75 exposure', run(scale(T, {'tme': 1.5, 'auct': 1.5}), 1.9, gf={'tme': 1/3, 'auct': 1/3}))]:
    r = dict(variant=nm)
    for per, a, b in [('06-15', '2006', '2015'), ('16-26', '2016', '2026')]:
        cg, sh, dd = stats(W, a, b); r[f'cagr_{per}'] = cg; r[f'sharpe_{per}'] = sh; r[f'dd_{per}'] = dd
    rows.append(r)
g = T.abs().sum(axis=1)
o = pd.DataFrame(rows).to_markdown(index=False); extra = 'TMF tracking/costs not modelled here (returns = 1x TLT exposure). ' + f'Uncapped gross: median {g.median():.2f}x, > 1.9x on {(g > 1.9).mean()*100:.0f}% of days. tme has its own column here.'
print(o); print(extra)
open('m4_tmf_gross.md', 'w').write('# Bond legs via TMF under the gross cap, 2006-26 (13 Dec 2026)\n\n' + __doc__ + '\n\n' + o + '\n\n' + extra + '\n')
