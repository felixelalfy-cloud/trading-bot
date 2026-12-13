"""13 Dec 2026: regression guard - replay the LIVE engine code (bf_live, DRY, stubbed broker) over 700 synthetic trading days
and compare holdings after each day with a plain reference of the same rules (research/mission/m4_replay.py did the same on
real 2023-26 data: 100% match). Sleeves: mrd (QQQ/SMH/XLK), rot (TLT/IAU), tme (VGLT), auct (SPTL). No network."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
os.environ.setdefault("ALPACA_KEY", "x"); os.environ.setdefault("ALPACA_SECRET", "y")
os.environ["BF_DRY"] = "true"
import numpy as np, pandas as pd
import bf_live
bf_live.log = lambda *a: None

ok = True
def check(name, cond):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name)

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
cfg = json.load(open(os.path.join(ROOT, "research/brute/live_tomorrow.json")))
sts = [s for s in cfg["strategies"] if s["id"] in ("mrd", "rot", "tme", "auct")]
syms = ["QQQ", "SMH", "XLK", "TLT", "IAU", "VGLT", "SPTL"]
rng = np.random.default_rng(7)
idx = pd.bdate_range("2023-01-02", periods=700)
C = pd.DataFrame({s: 100 * np.exp(np.cumsum(rng.normal(0.0003, 0.015, len(idx)))) for s in syms}, index=idx)
H = C * (1 + np.abs(rng.normal(0, 0.008, C.shape))); L = C * (1 - np.abs(rng.normal(0, 0.008, C.shape)))
days = [d.date() for d in idx]
auct = [days[k] for k in range(20, 700, 23)]
e = bf_live.Engine.__new__(bf_live.Engine)
e.cfg = dict(cfg, strategies=sts); e.shift = 0; e.n_orders = 0; e.tag = "bftest"
e.ledger = {"start_equity": 50000.0, "baseline_equity": 50000.0, "days": {}, "open_daily": {}}
e.equity = lambda: 50000.0; e.fit_gross = lambda n, sid, sym: n; e.moc_ok = lambda st: False
e._tdays = days; e._auct = auct; e.releases = {}
start = 260; live = {}
for i in range(start, len(days)):
    D = days[i]; e.today = D; e.done = set()
    e.open = {s: dict(sid=r["sid"], side=-1 if r["sid"] == "auct" else 1, qty=1, exit_tm=None, daily=True) for s, r in e.ledger["open_daily"].items()}
    e.daily_close = {s: C[s].iloc[:i].values for s in syms}
    e.bars = {s: pd.DataFrame({"high": [H[s].iloc[i]], "low": [L[s].iloc[i]], "close": [C[s].iloc[i]]}) for s in syms}
    e.price = lambda s, i=i: float(C[s].iloc[i])
    e.adjusted_closes = lambda ss, i=i: {s: C[s].iloc[:i].values for s in ss}
    e.mrd_exits(950); e.tom_exits(950)
    for st in sts: e.run_strategy(st, 950)
    live[D] = {(r["sid"], s) for s, r in e.ledger["open_daily"].items()}
ref = {D: set() for D in live}
for s in ("QQQ", "SMH", "XLK"):
    c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]); d = c.diff()
    rsi = 100 - 100 / (1 + d.clip(lower=0).ewm(alpha=0.5).mean() / (-d.clip(upper=0)).ewm(alpha=0.5).mean())
    sig = (ibs < 0.3) | ((rsi < 20) & (c > c.rolling(200).mean()))
    for D in ref:
        if sig.loc[pd.Timestamp(D)]: ref[D].add(("mrd", s))
mom = C[["TLT", "IAU"]] / C[["TLT", "IAU"]].shift(126) - 1; hold = None
for k, D in enumerate(days):
    if D not in ref: continue
    if hold: ref[D].add(("rot", hold))
    if k + 1 == len(days) or days[k + 1].month != D.month or k == start:
        m = mom.loc[pd.Timestamp(D)]; b = m.idxmax(); hold = b if m[b] > 0 else None
        ref[D] = {x for x in ref[D] if x[0] != "rot"} | ({("rot", hold)} if hold else set())
    md = [x for x in days if (x.year, x.month) == (D.year, D.month)]
    if len(md) >= 4 and md[-4] <= D < md[-1]: ref[D].add(("tme", "VGLT"))
    for a in auct:
        j = days.index(a)
        if days[j - 5] <= D < a: ref[D].add(("auct", "SPTL"))
for sid in ("mrd", "rot", "tme", "auct"):
    bad = [D for D in live if {x for x in live[D] if x[0] == sid} != {x for x in ref[D] if x[0] == sid}]
    npos = sum(len([x for x in live[D] if x[0] == sid]) for D in live)
    check(f"{sid}: live code holdings = reference on all {len(live)} days ({npos} position-days, mismatches {len(bad)}{' first ' + str(bad[0]) if bad else ''})", not bad and npos > 20)
# 13 Dec 2026: the EOD core shadow (tools/core_shadow.py) must hold what the engine holds (mrd + rot)
import core_shadow
cw = core_shadow.weights(C, H, L, start=str(days[start]))
bad = [D for D in live if {(("mrd" if s in core_shadow.MRD else "rot"), s) for s in cw.columns if cw.loc[pd.Timestamp(D), s] > 0}
       != {x for x in live[D] if x[0] in ("mrd", "rot")}]
check(f"core_shadow weights = engine holdings (mrd+rot) on all days (mismatches {len(bad)}{' first ' + str(bad[0]) if bad else ''})", not bad)
# tme / auct shadows: a return on day k means the engine held after the close of day k-1
core_shadow.COST = 0.0   # cost term would mark the exit day as non-zero
Cx = C.rename(columns={"VGLT": core_shadow.TME, "SPTL": core_shadow.AUCT})
tr = core_shadow.tme_run(Cx, start=str(days[start - 1]), w=0.5); ar = core_shadow.auct_run(Cx, start=str(days[start - 1]), w=0.5, dates=[str(a) for a in auct])
held_t = {days[days.index(d.date()) - 1] for d in tr.index if tr.loc[d] != 0 and d.date() in days}
held_a = {days[days.index(d.date()) - 1] for d in ar.index if ar.loc[d] != 0 and d.date() in days}
last_m = (days[-1].year, days[-1].month)
eng_t = {D for D in live if ("tme", "VGLT") in live[D]}; eng_a = {D for D in live if ("auct", "SPTL") in live[D]}
cut = lambda S: {D for D in S if (D.year, D.month) != last_m and D >= days[start]}
check(f"tme shadow window = engine tme holdings (finished months; {len(cut(eng_t))} days)", cut(held_t) == cut(eng_t))
check(f"auct shadow window = engine auct holdings ({len(cut(eng_a))} days)", cut(held_a) == cut(eng_a))
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
