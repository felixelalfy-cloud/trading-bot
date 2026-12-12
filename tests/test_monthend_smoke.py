"""13 Dec 2026: month-end smoke test of the REAL live config with a fake broker (DRY): on Mon 28 Dec 2026 (4th-last trading day)
tme buys VGLT next to MRD/ROT; on Thu 31 Dec (last day) tme sells VGLT and ROT makes its month-end decision, no exceptions."""
import os, sys, json, types
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
os.environ.setdefault("ALPACA_KEY", "x"); os.environ.setdefault("ALPACA_SECRET", "y")
os.environ["BF_DRY"] = "true"
import numpy as np, pandas as pd, bf_live
from datetime import date, timedelta
from zoneinfo import ZoneInfo
NY = ZoneInfo("America/New_York")
ok = True
def check(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
cfg = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "research/brute/live_tomorrow.json")))
syms = sorted({s for st in cfg["strategies"] for s in st["symbols"]})
HOL = {date(2026, 12, 25)}
def tdays(a, b): return [d.date() for d in pd.bdate_range(a, b) if d.date() not in HOL]

def engine(today, ledger):
    days = pd.DatetimeIndex([pd.Timestamp(d, tz=NY) for d in tdays(today - timedelta(days=430), today - timedelta(days=1))])
    class DC:
        def get_stock_bars(self, req):
            rows = []
            for s in req.symbol_or_symbols:
                c = (50.0 if s in ("TLT", "IAU", "VGLT") else 100.0) * (np.linspace(0.8, 1.0, len(days)) if s != "TLT" else np.linspace(1.1, 1.0, len(days)))
                rows.append(pd.DataFrame({"open": c, "high": c * 1.01, "low": c * 0.99, "close": c, "volume": 1e6},
                                         index=pd.MultiIndex.from_product([[s], days], names=["symbol", "timestamp"])))
            return types.SimpleNamespace(df=pd.concat(rows))
    class TC:
        def get_account(self): return types.SimpleNamespace(equity="50000", account_number="TEST")
        def get_all_positions(self): return []
        def get_calendar(self, req): return [types.SimpleNamespace(date=d) for d in tdays(today - timedelta(days=10), today + timedelta(days=45))]
    e = bf_live.Engine.__new__(bf_live.Engine)
    e.cfg = cfg; e.tc = TC(); e.dc = DC(); e.today = today; e.tag = "bf" + today.strftime("%m%d"); e.syms = syms
    e.done = set(); e.open = {s: dict(sid=r["sid"], side=1, qty=10, exit_tm=None, daily=True) for s, r in ledger.get("open_daily", {}).items()}
    e.bars = {}; e.last_fetch_slot = None; e.prev_close = {}; e.daily_close = {}; e.n_orders = 0; e.shift = 0; e.ledger = ledger
    e.fetch_daily()
    for s in syms:   # flat day, close in the middle of the range -> no MRD dip
        pc = e.prev_close[s]
        e.bars[s] = pd.DataFrame({"open": [pc], "high": [pc * 1.01], "low": [pc * 0.99], "close": [pc], "volume": [1e5], "tm": [945]})
    e.price = lambda s: float(e.bars[s].close.iloc[-1]); e.fetch_bars = lambda: True; e.releases = {}
    return e

def run_day(e):
    nowm = 15 * 60 + 50
    try:
        e.mrd_exits(nowm); e.tom_exits(nowm); e.pead_exits(nowm)
        for st in cfg["strategies"]: e.run_strategy(st, nowm)
        e.late_pass(15 * 60 + 58); e.time_exits(15 * 60 + 58); return False
    except Exception:
        import traceback; traceback.print_exc(); return True

L = {"start_equity": 50000.0, "baseline_equity": 50000.0, "days": {}, "open_daily": {}, "rot_last": "2026-11"}
e = engine(date(2026, 12, 28), L)
check("28 Dec steps run without exceptions", not run_day(e))
check("28 Dec: tme bought VGLT ~50%", e.open.get("VGLT", {}).get("sid") == "tme" and 0.45 * 50000 < e.open["VGLT"]["qty"] * e.price("VGLT") <= 0.5 * 50000)
check("28 Dec: ledger exit 31 Dec", L["open_daily"].get("VGLT", {}).get("exit") == "2026-12-31")
check("28 Dec: VGLT survives the 15:58 flatten", "VGLT" in e.open)
check("28 Dec: ROT did not re-decide mid-month", L.get("rot_last") == "2026-11")
e = engine(date(2026, 12, 29), L)
check("29 Dec runs, VGLT held, no 2nd buy", not run_day(e) and L["open_daily"]["VGLT"]["since"] == "2026-12-28")
e = engine(date(2026, 12, 31), L)
check("31 Dec steps run without exceptions", not run_day(e))
check("31 Dec: tme sold VGLT", "VGLT" not in L["open_daily"] and "VGLT" not in e.open)
check("31 Dec: ROT made its December decision", L.get("rot_last") == "2026-12")
# 12 Dec 2026: pre-auction short 'auct' through the real config (30y auction Wed 13 Jan 2027 -> day -5 = Wed 6 Jan)
HOL.add(date(2027, 1, 1))
L2 = {"start_equity": 50000.0, "baseline_equity": 50000.0, "days": {}, "open_daily": {}, "rot_last": "2026-12"}
e = engine(date(2027, 1, 5), L2)
check("5 Jan: no auct entry", not run_day(e) and "SPTL" not in e.open)
e = engine(date(2027, 1, 6), L2)
check("6 Jan steps run without exceptions", not run_day(e))
check("6 Jan: auct SHORT SPTL ~50%", e.open.get("SPTL", {}).get("side") == -1 and 0.45 * 50000 < e.open["SPTL"]["qty"] * e.price("SPTL") <= 0.5 * 50000)
check("6 Jan: SPTL survives the 15:58 flatten, exit 13 Jan", "SPTL" in e.open and L2["open_daily"]["SPTL"]["exit"] == "2027-01-13")
e = engine(date(2027, 1, 13), L2)
check("13 Jan: covered on the auction day", not run_day(e) and "SPTL" not in L2["open_daily"])
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
