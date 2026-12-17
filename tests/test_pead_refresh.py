"""13 Dec 2026: bf_live.pead_refresh - re-fetch at 15:50 when today's release had no EPS surprise at load time. Harness from
test_live_config_smoke.py."""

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
kinds = {s["kind"] for s in cfg["strategies"]}
check("live config kinds known to the engine", all(hasattr(bf_live.Engine, "s_" + k) for k in kinds))
TODAY = date(2026, 12, 14)
syms = sorted({s for st in cfg["strategies"] for s in st["symbols"]})
days = pd.bdate_range(end=TODAY - timedelta(days=1), periods=300, tz=NY)
class DC:
    def get_stock_bars(self, req):
        rows = []
        for s in req.symbol_or_symbols:
            base = 100.0 if s not in ("TLT", "IAU") else 50.0
            trend = np.linspace(0.8, 1.0, len(days)) if s != "TLT" else np.linspace(1.1, 1.0, len(days))
            c = base * trend
            rows.append(pd.DataFrame({"open": c, "high": c * 1.01, "low": c * 0.99, "close": c, "volume": 1e6},
                                     index=pd.MultiIndex.from_product([[s], days], names=["symbol", "timestamp"])))
        return types.SimpleNamespace(df=pd.concat(rows))
class TC:
    def get_account(self): return types.SimpleNamespace(equity="50000", account_number="TEST")
    def get_all_positions(self): return []
    def get_calendar(self, req):
        return [types.SimpleNamespace(date=d.date()) for d in pd.bdate_range(TODAY - timedelta(days=10), TODAY + timedelta(days=45))]
e = bf_live.Engine.__new__(bf_live.Engine)
e.cfg = cfg; e.tc = TC(); e.dc = DC(); e.today = TODAY; e.tag = "bf1214"; e.syms = syms
e.done = set(); e.open = {}; e.bars = {}; e.last_fetch_slot = None; e.prev_close = {}; e.daily_close = {}; e.n_orders = 0; e.shift = 0
e.ledger = {"start_equity": 50000.0, "baseline_equity": 50000.0, "days": {}, "open_daily": {}}
e.fetch_daily()
check("daily closes for every symbol", len(e.daily_close) == len(syms))
# today's 5-min bars: QQQ/SMH/XLK close at the day's low (IBS ~0) -> MRD buys; AAPL gapped +8% and held
for s in syms:
    pc = e.prev_close[s]
    if s in ("QQQ", "SMH", "XLK"): o, h, l, c = pc, pc * 1.005, pc * 0.97, pc * 0.971
    elif s == "AAPL": o, h, l, c = pc * 1.08, pc * 1.10, pc * 1.075, pc * 1.095
    else: o = h = l = c = pc
    e.bars[s] = pd.DataFrame({"open": [o], "high": [h], "low": [l], "close": [c], "volume": [1e5], "tm": [945]})
last = {s: float(e.bars[s].close.iloc[-1]) for s in syms}
e.price = lambda s: last[s]
e.fetch_bars = lambda: True

import pead
calls = []
def fake_load(symbols, today, log=print, **k):
    calls.append(tuple(symbols)); return {"AAPL": [(datetime(2026, 12, 14, 7, 0, tzinfo=NY), FAKE_SP)]}
pead.load_releases = fake_load
nowm = 15 * 60 + 50
pst = [st for st in cfg["strategies"] if st["id"] == "pead"][0]
# case 1: pre-open release today, surprise missing at load -> re-fetch finds +12% -> BUY
FAKE_SP = 12.0   # strong event (live pead trades strong events only since 17 Dec 2026)
e.releases = {"AAPL": [(datetime(2026, 12, 14, 7, 0, tzinfo=NY), float("nan"))]}
e.run_strategy(pst, nowm)
check("refresh: re-fetched once for AAPL", calls == [("AAPL",)])
check("refresh: AAPL bought after re-fetch (gap +8%, held, beat)", e.open.get("AAPL", {}).get("sid") == "pead")
# case 2: re-fetch still has no surprise -> no buy, only one re-fetch per symbol per run
e.open.pop("AAPL", None); e.ledger["open_daily"].pop("AAPL", None); e.done.clear(); calls.clear(); e._pead_refetched = set()
FAKE_SP = float("nan")
e.releases = {"AAPL": [(datetime(2026, 12, 14, 7, 0, tzinfo=NY), float("nan"))]}
e.run_strategy(pst, nowm); e.done.clear(); e.run_strategy(pst, nowm + 1)
check("refresh: still no surprise -> no buy", "AAPL" not in e.open)
check("refresh: at most one re-fetch per symbol", calls == [("AAPL",)])
# case 3: release with a surprise already -> no re-fetch
e.done.clear(); calls.clear(); e._pead_refetched = set()
e.releases = {"AAPL": [(datetime(2026, 12, 14, 7, 0, tzinfo=NY), 13.0)]}
e.run_strategy(pst, nowm)
check("refresh: surprise known -> no re-fetch", calls == [] and e.open.get("AAPL", {}).get("sid") == "pead")
# case 4: old release (reaction day not today) without surprise -> no re-fetch
e.open.pop("AAPL", None); e.ledger["open_daily"].pop("AAPL", None); e.done.clear(); calls.clear(); e._pead_refetched = set()
e.releases = {"AAPL": [(datetime(2026, 12, 9, 16, 30, tzinfo=NY), float("nan"))]}
e.run_strategy(pst, nowm)
check("refresh: old release -> no re-fetch", calls == [])
# case 5: re-fetch raises -> keeps going, no crash
def boom(*a, **k): raise RuntimeError("net down")
pead.load_releases = boom; e.done.clear(); e._pead_refetched = set()
e.releases = {"AAPL": [(datetime(2026, 12, 14, 7, 0, tzinfo=NY), float("nan"))]}
try: e.run_strategy(pst, nowm); crashed = False
except Exception: crashed = True
check("refresh: re-fetch error -> no crash, no buy", not crashed and "AAPL" not in e.open)
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
