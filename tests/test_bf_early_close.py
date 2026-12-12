"""10 Dec 2026 (night worker): bf_live on half days (24 Dec closes 13:00 NY). The MRD check must run at 12:50, not 15:50
(the market is closed by then and the entry/exit would be missed). Fake engine, no network, no orders.
Run: python tests/test_bf_early_close.py   (exit 1 on any FAIL)"""
import os, sys, types, datetime as _dt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
os.environ.setdefault("ALPACA_KEY", "x"); os.environ.setdefault("ALPACA_SECRET", "y")
import numpy as np, pandas as pd
import bf_live
bf_live.log = lambda *a: print(*a)          # never write into logs/bf_live during tests
from datetime import date

NY = bf_live.NY; dt = _dt.datetime; O = lambda **k: types.SimpleNamespace(**k)
ok = True
def check(name, cond, detail=""):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name + (f"  {detail}" if detail else ""))

# ---- unit: close_shift / hm_close ----
half = O(is_open=True, next_close=dt(2026, 12, 24, 13, 0, tzinfo=NY))
norm = O(is_open=True, next_close=dt(2026, 12, 10, 16, 0, tzinfo=NY))
utc_half = O(is_open=True, next_close=dt(2026, 12, 24, 18, 0, tzinfo=_dt.timezone.utc))
check("1 half day shift 180", bf_live.close_shift(half) == 180)
check("2 normal day shift 0", bf_live.close_shift(norm) == 0)
check("3 UTC close converted (18:00 UTC = 13:00 NY)", bf_live.close_shift(utc_half) == 180)
check("4 market closed -> 0", bf_live.close_shift(O(is_open=False, next_close=dt(2026, 12, 24, 13, 0, tzinfo=NY))) == 0)
check("5 clock without next_close -> 0", bf_live.close_shift(O(is_open=True)) == 0)
check("6 15:50 -> 12:50 on half day", bf_live.hm_close("15:50", 180) == 12 * 60 + 50)
check("7 16:02 session end -> 13:02", bf_live.hm_close("16:02", 180) == 13 * 60 + 2)
check("8 morning times not shifted (10:30)", bf_live.hm_close("10:30", 180) == 10 * 60 + 30)
check("9 normal day unchanged", bf_live.hm_close("15:50", 0) == 15 * 60 + 50)

# ---- MRD entry window with a fake engine ----
def engine(shift):
    e = bf_live.Engine.__new__(bf_live.Engine)
    e.shift = shift; e.today = date(2026, 12, 24); e.done = set(); e.open = {}; e.ledger = {"open_daily": {}}
    e.entered = []
    closes = np.linspace(600, 640, 230)                    # rising -> above SMA200
    e.daily_close = {"QQQ": closes}
    e.price = lambda s: 601.0                              # close near the day low -> IBS low -> BUY
    def enter(st, sym, side, **k): e.entered.append(sym); e.open[sym] = dict(sid=st["id"], side=1, qty=1, daily=True)
    e.enter = enter
    return e
g = pd.DataFrame({"high": [612.0, 610.0], "low": [600.0, 601.0], "close": [605.0, 601.0]})
st = {"id": "mrd", "kind": "mrd", "symbols": ["QQQ", "SMH", "XLK"], "p": {"ibs": 0.3, "rsi": 20, "exit_ibs": 0.7, "max_hold": 1, "at": "15:50"}}
e = engine(180); e.s_mrd(st, "QQQ", g, 12 * 60 + 50, st["p"])
check("10 half day: MRD buys at 12:50", e.entered == ["QQQ"], str(e.entered))
e = engine(180); e.s_mrd(st, "QQQ", g, 15 * 60 + 50, st["p"])
check("11 half day: nothing at 15:50 (market closed)", e.entered == [])
e = engine(0); e.s_mrd(st, "QQQ", g, 12 * 60 + 50, st["p"])
check("12 normal day: nothing at 12:50", e.entered == [])
e = engine(0); e.s_mrd(st, "QQQ", g, 15 * 60 + 50, st["p"])
check("13 normal day: MRD buys at 15:50", e.entered == ["QQQ"])

# ---- MRD exit of yesterday's position on the half day ----
e = engine(180); e.cfg = {"strategies": [st]}; e.bars = {"QQQ": pd.DataFrame({"high": [612.0], "low": [600.0], "close": [611.0]})}
e.price = lambda s: 611.0                                 # IBS high -> exit
e.ledger = {"open_daily": {"QQQ": {"sid": "mrd", "since": "2026-12-23", "days": 0}}}
closed = []
def close(sym, why):
    closed.append(sym)
    e.finish_exit(sym)
e.close = close
e.mrd_exits(12 * 60 + 50)
check("14 half day: yesterday's MRD position exits at 12:50", closed == ["QQQ"] and "QQQ" not in e.ledger["open_daily"], str(closed))

print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
