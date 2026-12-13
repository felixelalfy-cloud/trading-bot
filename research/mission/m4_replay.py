"""Replay of the LIVE engine code (tools/bf_live.py, DRY, stubbed broker) over 2023-2026 daily data vs a plain
close-based reference of the same rules (13 Dec 2026, worker). Checks that the code the paper account runs holds the
same positions the backtests assume, for mrd (QQQ/SMH/XLK), rot (TLT/IAU), tme (VGLT) and auct (SPTL).
Stub: each day one 'bar' = the day's high/low/close, price = close, decision at 15:50 (as if the 15:50 bar were the close).
Holdings are compared after each day's run. PEAD is not covered (needs the release feed)."""
import os, sys, json
from datetime import date
import numpy as np, pandas as pd, yfinance as yf
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
os.environ.setdefault('ALPACA_KEY', 'x'); os.environ.setdefault('ALPACA_SECRET', 'y'); os.environ['BF_DRY'] = 'true'
import bf_live
bf_live.log = lambda *a: None
cfg = json.load(open(os.path.join(ROOT, 'research/brute/live_tomorrow.json')))
sts = [s for s in cfg['strategies'] if s['id'] in ('mrd', 'rot', 'tme', 'auct')]
syms = ['QQQ', 'SMH', 'XLK', 'TLT', 'IAU', 'VGLT', 'SPTL']
raw = yf.download(syms, start='2021-06-01', end='2026-12-12', auto_adjust=False, progress=False)
C, H, L, A = raw['Close'], raw['High'], raw['Low'], raw['Adj Close']
days = [d.date() for d in C.index]
auct = [pd.Timestamp(x).date() for x in pd.read_csv('auction_dates_30y.csv')['date']]
e = bf_live.Engine.__new__(bf_live.Engine)
e.cfg = dict(cfg, strategies=sts); e.shift = 0; e.n_orders = 0; e.tag = 'bfrep'
e.ledger = {'start_equity': 50000.0, 'baseline_equity': 50000.0, 'days': {}, 'open_daily': {}}
e.equity = lambda: 50000.0; e.fit_gross = lambda n, sid, sym: n
e._tdays = days; e._auct = auct; e.releases = {}
e.moc_ok = lambda st: False
start = days.index(date(2023, 1, 3)); live_hold = {}
for i in range(start, len(days)):
    D = days[i]; e.today = D; e.done = set()
    e.open = {s: dict(sid=r['sid'], side=-1 if r['sid'] == 'auct' else 1, qty=1, exit_tm=None, daily=True) for s, r in e.ledger['open_daily'].items()}
    e.daily_close = {s: C[s].iloc[:i].dropna().values for s in syms}
    e.bars = {s: pd.DataFrame({'high': [H[s].iloc[i]], 'low': [L[s].iloc[i]], 'close': [C[s].iloc[i]]}) for s in syms}
    e.price = lambda s, i=i: float(C[s].iloc[i])
    # live: Alpaca adjusted history as of today (latest adj ~= raw), today's price raw -> rescale so adj(day i) = raw(day i)
    e.adjusted_closes = lambda ss, i=i: {s: (A[s].iloc[:i] * (C[s].iloc[i] / A[s].iloc[i])).dropna().values for s in ss}
    nowm = 15 * 60 + 50
    e.mrd_exits(nowm); e.tom_exits(nowm)
    for st in sts: e.run_strategy(st, nowm)
    live_hold[D] = {(r['sid'], s) for s, r in e.ledger['open_daily'].items()}
# reference from closes (full history)
ref = {D: set() for D in live_hold}
for s in ('QQQ', 'SMH', 'XLK'):
    c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]); d = c.diff()
    rsi = 100 - 100 / (1 + d.clip(lower=0).ewm(alpha=0.5).mean() / (-d.clip(upper=0)).ewm(alpha=0.5).mean())
    sig = (ibs < 0.3) | ((rsi < 20) & (c > c.rolling(200).mean()))
    for D in ref:
        if sig.loc[pd.Timestamp(D)]: ref[D].add(('mrd', s))
mom = A[['TLT', 'IAU']] / A[['TLT', 'IAU']].shift(126) - 1
hold = None
for k, D in enumerate(days):
    if D in ref and hold: ref[D].add(('rot', hold))
    last_of_month = k + 1 == len(days) or days[k + 1].month != D.month
    if D in ref and (last_of_month or D == days[start]):
        m = mom.loc[pd.Timestamp(D)]; b = m.idxmax(); hold = b if m[b] > 0 else None
        ref[D] = {x for x in ref[D] if x[0] != 'rot'} | ({('rot', hold)} if hold else set())
for k, D in enumerate(days):
    if D not in ref: continue
    md = [x for x in days if (x.year, x.month) == (D.year, D.month)]
    if len(md) >= 4 and md[-4] <= D < md[-1]: ref[D].add(('tme', 'VGLT'))
    for a in auct:
        if a in days:
            j = days.index(a)
            if days[j - 5] <= D < a: ref[D].add(('auct', 'SPTL'))
rows = []; mism = []
for sid in ('mrd', 'rot', 'tme', 'auct'):
    n = agree = nl = nr = 0
    for D in live_hold:
        a = {x for x in live_hold[D] if x[0] == sid}; b = {x for x in ref[D] if x[0] == sid}
        n += 1; agree += a == b; nl += len(a); nr += len(b)
        if a != b: mism.append((str(D), sid, sorted(a), sorted(b)))
    rows.append(dict(sleeve=sid, days=n, agree=agree, pct=round(100 * agree / n, 1), live_pos_days=nl, ref_pos_days=nr))
o = pd.DataFrame(rows).to_markdown(index=False); print(o)
pd.to_pickle(live_hold, '/tmp/claude-0/core_hold.pkl')
mm = pd.DataFrame(mism, columns=['day', 'sleeve', 'live', 'ref'])
print(mm.head(30).to_string())
open('m4_replay.md', 'w').write('# Live engine code replay vs reference rules (13 Dec 2026)\n\n' + __doc__ + '\n\n' + o +
                               '\n\nMismatches (first 40):\n\n' + mm.head(40).to_markdown(index=False) + '\n')
