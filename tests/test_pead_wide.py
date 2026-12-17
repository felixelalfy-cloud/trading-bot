"""12 Dec 2026 pm: peadw sleeve (strong events only on the 239 extra names), shared PEAD max_open, bar_syms() filter.
Real live config, fake broker/data (DRY), like test_live_config_smoke.py."""
import os, sys, json, types
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
os.environ.setdefault("ALPACA_KEY", "x"); os.environ.setdefault("ALPACA_SECRET", "y")
os.environ["BF_DRY"] = "true"
import numpy as np, pandas as pd, bf_live
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
NY = ZoneInfo("America/New_York")
ok = True
def check(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
cfg = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "research/brute/live_tomorrow.json")))
by = {s["id"]: s for s in cfg["strategies"]}
check("peadw sleeve in config, kind pead, strong-only", "peadw" in by and by["peadw"]["kind"] == "pead" and by["peadw"]["p"]["w_weak"] == 0)
check("pead sleeve strong-only since 17 Dec 2026 (m3_peadw_broad.md: weak events -0.6% (pead names) / -1.6% (peadw names) per trade since 2019)", by["pead"]["p"]["w_weak"] == 0)
check("peadw names do not overlap pead names", not set(by["peadw"]["symbols"]) & set(by["pead"]["symbols"]))
TODAY = date(2026, 12, 14)
syms = sorted({s for st in cfg["strategies"] for s in st["symbols"]})
days = pd.bdate_range(end=TODAY - timedelta(days=1), periods=300, tz=NY)
asked = []
class DC:
    def get_stock_bars(self, req):
        asked.append(list(req.symbol_or_symbols)); rows = []
        for s in req.symbol_or_symbols:
            c = np.linspace(80, 100, len(days))
            rows.append(pd.DataFrame({"open": c, "high": c * 1.01, "low": c * 0.99, "close": c, "volume": 1e6},
                                     index=pd.MultiIndex.from_product([[s], days], names=["symbol", "timestamp"])))
        return types.SimpleNamespace(df=pd.concat(rows))
class TC:
    def get_account(self): return types.SimpleNamespace(equity="50000", account_number="TEST")
    def get_all_positions(self): return []
    def get_calendar(self, req):
        return [types.SimpleNamespace(date=d.date()) for d in pd.bdate_range(TODAY - timedelta(days=10), TODAY + timedelta(days=45))]
def engine():
    e = bf_live.Engine.__new__(bf_live.Engine)
    e.cfg = cfg; e.tc = TC(); e.dc = DC(); e.today = TODAY; e.tag = "bf1214"; e.syms = syms
    e.done = set(); e.open = {}; e.bars = {}; e.last_fetch_slot = None; e.prev_close = {}; e.daily_close = {}; e.n_orders = 0; e.shift = 0
    e.ledger = {"start_equity": 50000.0, "baseline_equity": 50000.0, "days": {}, "open_daily": {}}
    e.fetch_daily(); return e
W1, W2 = by["peadw"]["symbols"][:2]
rel_ts = datetime(2026, 12, 11, 16, 30, tzinfo=NY)
def setup(e, moves):
    for s in syms:
        pc = e.prev_close[s]
        if s in moves: o = pc * moves[s]; h, l, c = o * 1.02, o * 0.995, o * 1.015
        else: o = h = l = c = pc
        e.bars[s] = pd.DataFrame({"open": [o], "high": [h], "low": [l], "close": [c], "volume": [1e5], "tm": [945]})
    last = {s: float(e.bars[s].close.iloc[-1]) for s in syms}; e.price = lambda s: last[s]; return last
# 1) weak event on a peadw name (gap 6%, surprise 3%) -> no buy; strong (gap 12%) -> 10%
e = engine(); last = setup(e, {W1: 1.06, W2: 1.12})
e.releases = {W1: [(rel_ts, 3.0)], W2: [(rel_ts, 3.0)]}
for st in cfg["strategies"]: e.run_strategy(st, 15 * 60 + 50)
check("peadw weak event -> no buy", W1 not in e.open)
check("peadw strong event (gap 12%) -> buy ~10%", e.open.get(W2, {}).get("sid") == "peadw" and 0.09 * 50000 < e.open[W2]["qty"] * last[W2] <= 0.10 * 50000)
check("ledger keeps peadw hold", e.ledger["open_daily"].get(W2, {}).get("sid") == "peadw")
# 2) shared max_open: 5 pead holds already open -> peadw strong event skipped
e = engine(); last = setup(e, {W2: 1.12}); e.releases = {W2: [(rel_ts, 3.0)]}
for k in range(5): e.ledger["open_daily"][f"H{k}"] = {"sid": "pead", "since": "2026-12-01", "days": 5}
for st in cfg["strategies"]: e.run_strategy(st, 15 * 60 + 50)
check("shared max_open 5 across pead + peadw", W2 not in e.open)
# 3) bar_syms: only non-PEAD names + PEAD names with a release + held
e = engine(); e.releases = {W2: [(rel_ts, 3.0)]}; e.open = {"AAPL": dict(sid="pead", side=1, qty=1, exit_tm=None, daily=True)}
b = set(e.bar_syms())
check("bar_syms has MRD/ROT names", {"QQQ", "SMH", "XLK", "TLT", "IAU"} <= b)
check("bar_syms has the PEAD name with a release and the held one", W2 in b and "AAPL" in b)
check("bar_syms drops the other PEAD names", W1 not in b and len(b) == 10)
asked.clear(); e.fetch_bars(); check("fetch_bars asks only bar_syms", set(asked[-1]) == b)
e.releases = {}; e.open = {}
check("no releases -> 8 core names", set(e.bar_syms()) == {"QQQ", "SMH", "XLK", "TLT", "IAU", "VGLT", "SPTL", "SCHQ"})
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
