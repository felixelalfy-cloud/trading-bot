"""Replay of the LIVE PEAD code (tools/bf_live.py s_pead/pead_exits + tools/pead.py, DRY, stubbed broker) over 2023-2026
vs the research capacity sim (pead_widen_sim.py logic: gap >= 5%, held, surprise > 0; pead all events, peadw strong only;
max 5 open shared; strong 10% / weak 5%) (13 Dec 2026, worker).
Releases are stubbed from the research event files (release 08:00 NY on the reaction day); price at 15:50 = daily close."""
import os, sys, json
from datetime import date, datetime
import numpy as np, pandas as pd, yfinance as yf
from zoneinfo import ZoneInfo
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
os.environ.setdefault('ALPACA_KEY', 'x'); os.environ.setdefault('ALPACA_SECRET', 'y'); os.environ['BF_DRY'] = 'true'
import bf_live
bf_live.log = lambda *a: None
NY = ZoneInfo('America/New_York')
cfg = json.load(open(os.path.join(ROOT, 'research/brute/live_tomorrow.json')))
sts = [s for s in cfg['strategies'] if s['kind'] == 'pead']
names = list(dict.fromkeys(x for s in sts for x in s['symbols']))
ev = pd.concat([pd.read_csv('pead_events.csv', parse_dates=['day']), pd.read_csv('pead_events_wide.csv', parse_dates=['day'])])
ev = ev[(ev.day >= '2023-01-03') & ev.sym.isin(names)].dropna(subset=['surprise'])
cache = '/tmp/claude-0/pead_px.pkl'
if os.path.exists(cache): raw = pd.read_pickle(cache)
else:
    raw = yf.download(sorted(set(ev.sym)) + ['SPY'], start='2022-10-01', end='2026-12-12', auto_adjust=False, progress=False, threads=True)
    raw.to_pickle(cache)
O, C = raw['Open'], raw['Close']
days = [d.date() for d in C['SPY'].dropna().index]
rel_by_day = {}
for r in ev.itertuples():
    rel_by_day.setdefault(r.day.date(), {})[r.sym] = [(datetime(r.day.year, r.day.month, r.day.day, 8, 0, tzinfo=NY), float(r.surprise))]
e = bf_live.Engine.__new__(bf_live.Engine)
e.cfg = dict(cfg, strategies=sts); e.shift = 0; e.n_orders = 0; e.tag = 'bfrep'
e.ledger = {'start_equity': 50000.0, 'baseline_equity': 50000.0, 'days': {}, 'open_daily': {}}
e.equity = lambda: 50000.0; e.fit_gross = lambda n, sid, sym: n; e.moc_ok = lambda st: False
e._tdays = days
_enter = e.enter
def enter2(st, *a, **k):
    e._last_frac = st.get('frac'); return _enter(st, *a, **k)
e.enter = enter2
start = days.index(date(2023, 1, 3)); trades = []; hold_by_day = {}; wt = {}
pos = {d: i for i, d in enumerate(C.index.date)}
for i in range(start, len(days)):
    D = days[i]; e.today = D; e.done = set(); k = pos[D]
    e.open = {s: dict(sid=r['sid'], side=1, qty=1, exit_tm=None, daily=True) for s, r in e.ledger['open_daily'].items()}
    e.releases = rel_by_day.get(D, {})
    cand = list(e.releases) + list(e.open)
    e.bars = {s: pd.DataFrame({'open': [O[s].iloc[k]], 'close': [C[s].iloc[k]]}) for s in cand if s in C and C[s].iloc[k] == C[s].iloc[k]}
    e.prev_close = {s: float(C[s].iloc[k - 1]) for s in e.bars}
    e.daily_close = {s: C[s].iloc[:k].dropna().values for s in e.bars}
    e.daily_open = {s: O[s].iloc[:k].dropna().values for s in e.bars}
    e.daily_last = {s: days[i - 1] for s in e.bars}
    e.price = lambda s, k=k: float(C[s].iloc[k])
    before = set(e.ledger['open_daily'])
    nowm = 15 * 60 + 50
    e.pead_exits(nowm)
    for st in sts: e.run_strategy(st, nowm)
    for s in set(e.ledger['open_daily']) - before:
        trades.append(dict(day=D, sym=s, sid=e.ledger['open_daily'][s]['sid'])); wt[s] = e._last_frac
    e.ledger['days'][str(D)] = {}
    hold_by_day[D] = {s: (r['sid'], wt.get(s)) for s, r in e.ledger['open_daily'].items()}
L = pd.DataFrame(trades); pd.to_pickle(hold_by_day, '/tmp/claude-0/pead_hold.pkl')
# reference: research capacity sim
def evs(f, src):
    x = pd.read_csv(f, parse_dates=['day']); x = x[(x.gap >= 5) & (x.held) & (x.surprise > 0)].copy()
    x['strong'] = (x.gap >= 10) | (x.surprise >= 10); x['src'] = src; return x
a = evs('pead_events.csv', 'live'); b = evs('pead_events_wide.csv', 'wide'); b = b[b.strong]
E = pd.concat([a, b]); E = E[(E.day >= '2023-01-03') & E.sym.isin(names)].sort_values(['day', 'strong'], ascending=[True, False])
open_until = []; ref = []
for r in E.itertuples():
    open_until = [d for d in open_until if d > r.day]
    if len(open_until) >= 5: continue
    open_until.append(r.day + pd.Timedelta(days=56)); ref.append(dict(day=r.day.date(), sym=r.sym, strong=r.strong, src=r.src))
R = pd.DataFrame(ref)
lk = set(zip(L.day, L.sym)); rk = set(zip(R.day, R.sym))
# signal-level check (no capacity): every qualifying event the engine saw as a signal?
sig_ref = set(zip(E.day.dt.date, E.sym))
out = [f'Engine trades {len(L)}, reference trades {len(R)}, both {len(lk & rk)}, engine only {len(lk - rk)}, ref only {len(rk - lk)}.',
       f'Qualifying events 2023-26 (before capacity): {len(sig_ref)}; engine took {len(lk & sig_ref)} of them; engine trades not qualifying: {len(lk - sig_ref)}.']
diff = pd.DataFrame(sorted([(str(d), s, 'engine only') for d, s in lk - rk] + [(str(d), s, 'ref only') for d, s in rk - lk]), columns=['day', 'sym', 'side'])
print('\n'.join(out)); print(diff.to_string())
open('m4_replay_pead.md', 'w').write('# Live PEAD code replay vs research sim (13 Dec 2026)\n\n' + __doc__ + '\n\n' + '\n'.join('- ' + x for x in out) +
                                    '\n\nDifferences:\n\n' + diff.to_markdown(index=False) + '\n')
