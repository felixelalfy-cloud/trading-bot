"""13 Dec 2026: regression guard - the live PEAD code (bf_live s_pead/pead_exits, DRY, stubbed broker) and the EOD PEAD
shadow (tools/pead_shadow.trades) must pick the same trades on the same data. Synthetic 320 days, 40 names in two sleeves
(pead all events, peadw strong only), random earnings releases. research/mission/m4_replay_pead.md did this on real
2023-26 data: 88 of 88 identical. No network."""
import os, sys, json
from datetime import datetime
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
os.environ.setdefault("ALPACA_KEY", "x"); os.environ.setdefault("ALPACA_SECRET", "y"); os.environ["BF_DRY"] = "true"
import numpy as np, pandas as pd
import bf_live, pead_shadow
bf_live.log = lambda *a: None
NY = ZoneInfo("America/New_York")
ok = True
def check(name, cond):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name)

rng = np.random.default_rng(11)
idx = pd.bdate_range("2025-01-02", periods=320); days = [d.date() for d in idx]
A = [f"A{i:02d}" for i in range(20)]; B = [f"B{i:02d}" for i in range(20)]
C = pd.DataFrame({s: 50 * np.exp(np.cumsum(rng.normal(0, 0.02, len(idx)))) for s in A + B + ["SPY"]}, index=idx)
O = C.shift(1) * (1 + rng.normal(0, 0.01, C.shape)); O.iloc[0] = C.iloc[0]
rel = {}
for s in A + B:                                       # ~4 releases per name; force big gaps on some
    for k in rng.choice(range(5, 310), 4, replace=False):
        g = rng.choice([0.02, 0.06, 0.12]); O.iloc[k, O.columns.get_loc(s)] = C[s].iloc[k - 1] * (1 + g)
        C.iloc[k, C.columns.get_loc(s)] = O[s].iloc[k] * (1 + rng.choice([-0.01, 0.01, 0.02]))
        d = days[k]; rel.setdefault(s, []).append((datetime(d.year, d.month, d.day, 8, 0, tzinfo=NY), float(rng.choice([-3.0, 4.0, 15.0]))))
base = {"gap": 0.05, "w": 0.1, "hold": 40, "max_open": 5, "at": "15:50", "w_weak": 0.05, "strong_gap": 0.1, "strong_sp": 10.0}
sts = [{"id": "pead", "kind": "pead", "symbols": A, "p": dict(base)}, {"id": "peadw", "kind": "pead", "symbols": B, "p": dict(base, w_weak=0.0)}]
e = bf_live.Engine.__new__(bf_live.Engine)
e.cfg = {"name": "t", "virtual_equity": 50000, "max_open": 11, "strategies": sts}; e.shift = 0; e.n_orders = 0; e.tag = "bft"
e.ledger = {"start_equity": 50000.0, "baseline_equity": 50000.0, "days": {}, "open_daily": {}}
e.equity = lambda: 50000.0; e.fit_gross = lambda n, sid, sym: n; e.moc_ok = lambda st: False; e._tdays = days
eng = set()
for i in range(1, len(days)):
    D = days[i]; e.today = D; e.done = set()
    e.open = {s: dict(sid=r["sid"], side=1, qty=1, exit_tm=None, daily=True) for s, r in e.ledger["open_daily"].items()}
    e.releases = {s: [x for x in v if x[0].date() == D] for s, v in rel.items() if any(x[0].date() == D for x in v)}
    e.bars = {s: pd.DataFrame({"open": [O[s].iloc[i]], "close": [C[s].iloc[i]]}) for s in A + B}
    e.prev_close = {s: float(C[s].iloc[i - 1]) for s in A + B}
    e.daily_close = {s: C[s].iloc[:i].values for s in A + B}; e.daily_open = {s: O[s].iloc[:i].values for s in A + B}
    e.daily_last = {s: days[i - 1] for s in A + B}
    e.price = lambda s, i=i: float(C[s].iloc[i])
    before = set(e.ledger["open_daily"])
    e.pead_exits(950)
    for st in sts: e.run_strategy(st, 950)
    eng |= {(D, s) for s in set(e.ledger["open_daily"]) - before}
    e.ledger["days"][str(D)] = {}
pmap = {s: sts[0]["p"] for s in A}; pmap.update({s: sts[1]["p"] for s in B}); rank = {s: 0 for s in A}; rank.update({s: 1 for s in B})
T, _ = pead_shadow.trades(O, C, rel, start=str(days[1]), p=sts[0]["p"], pmap=pmap, rank=rank)
sh = set(zip(T.entry, T.sym))
check(f"engine took >= 10 trades ({len(eng)})", len(eng) >= 10)
check(f"engine trades = shadow trades (engine {len(eng)}, shadow {len(sh)}, diff {sorted(eng ^ sh)[:3]})", eng == sh)
check("peadw never trades a weak event", all(T[T.sym.str.startswith("B")].w == 0.1))
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
