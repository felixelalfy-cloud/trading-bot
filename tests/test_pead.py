"""12 Dec 2026: PEAD strategy in bf_live (DRY): signal rules, entry size, 40-day hold, protection from same-day/next-day exits."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
os.environ.setdefault("ALPACA_KEY", "x"); os.environ.setdefault("ALPACA_SECRET", "y")
os.environ["BF_DRY"] = "true"
import bf_live, pead
import pandas as pd
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
NY = ZoneInfo("America/New_York")

ok = True
def check(name, cond):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name)

td = [date(2027, 1, d) for d in (4, 5, 6, 7, 8, 11, 12, 13, 14, 15)]
amc = datetime(2027, 1, 5, 16, 5, tzinfo=NY)      # after close Tue -> reacts Wed 6 Jan
bmo = datetime(2027, 1, 6, 7, 0, tzinfo=NY)       # before open Wed -> reacts Wed 6 Jan
check("after-close release reacts next session", pead.reaction_day(amc, td) == date(2027, 1, 6))
check("pre-open release reacts same session", pead.reaction_day(bmo, td) == date(2027, 1, 6))
check("weekend release reacts Monday", pead.reaction_day(datetime(2027, 1, 9, 10, 0, tzinfo=NY), td) == date(2027, 1, 11))
T = date(2027, 1, 6)
check("buy: gap 6%, held, surprise +4", pead.signal(T, amc, td, 106, 100, 108, 4.0)[0])
check("no: gap 4%", not pead.signal(T, amc, td, 104, 100, 108, 4.0)[0])
check("no: gap faded", not pead.signal(T, amc, td, 106, 100, 105, 4.0)[0])
check("no: negative surprise", not pead.signal(T, amc, td, 106, 100, 108, -2.0)[0])
check("no: surprise missing (NaN)", not pead.signal(T, amc, td, 106, 100, 108, float("nan"))[0])
check("no: wrong day", not pead.signal(date(2027, 1, 7), amc, td, 106, 100, 108, 4.0)[0])

# engine flow
cfg = {"name": "t", "virtual_equity": 50000, "max_open": 40,
       "strategies": [{"id": "pead", "kind": "pead", "p": {"gap": 0.05, "w": 0.10, "hold": 3, "max_open": 1, "at": "15:50"}, "symbols": ["AAA", "BBB"]}]}
e = bf_live.Engine.__new__(bf_live.Engine)
e.cfg = cfg; e.today = T; e.ledger = {"start_equity": 50000.0, "baseline_equity": 50000.0, "days": {}, "open_daily": {}}
e.done = set(); e.open = {}; e.n_orders = 0; e.tag = "bf0106"; e.shift = 0; e._tdays = td
e.equity = lambda: 50000.0; e.price = lambda s: 108.0
e.prev_close = {"AAA": 100.0, "BBB": 100.0}
e.releases = {"AAA": [(amc, 4.0)], "BBB": [(bmo, 9.0)]}
g = pd.DataFrame({"open": [106.0], "high": [109.0], "low": [105.0], "close": [108.0]})
st = cfg["strategies"][0]
e.s_pead(st, "AAA", g, 15 * 60 + 30, st["p"])
check("nothing before 15:50", "AAA" not in e.open)
e.s_pead(st, "AAA", g, 15 * 60 + 50, st["p"])
check("AAA entered 46 shares (10% of 50k / 108)", e.open.get("AAA", {}).get("qty") == 46)
check("ledger open_daily has AAA as pead", e.ledger["open_daily"].get("AAA", {}).get("sid") == "pead")
e.s_pead(st, "BBB", g, 15 * 60 + 51, st["p"])
check("BBB skipped: max_open 1", "BBB" not in e.open)
e.time_exits(15 * 60 + 55)
check("time_exits keeps AAA on entry day", "AAA" in e.open)
for i, d in enumerate([date(2027, 1, 7), date(2027, 1, 8)], 1):
    e.today = d; e.done = set(); e.pead_exits(15 * 60 + 50); e.time_exits(15 * 60 + 55)
    check(f"day {i}: still held", "AAA" in e.ledger["open_daily"] and "AAA" in e.open)
e.today = date(2027, 1, 11); e.done = set(); e.pead_exits(15 * 60 + 50)
check("day 3 (= hold): closed", "AAA" not in e.ledger["open_daily"] and "AAA" not in e.open)
# safety flatten at end of day must keep a PEAD hold but close a stray position
class P:  # fake position
    def __init__(s, sym, q): s.symbol, s.qty = sym, q
class TC:
    def get_all_positions(self): return [P("AAA", "46"), P("ZZZ", "10")]
e.today = date(2027, 1, 12); e.done = set(); e.flattened = False
e.ledger["open_daily"]["AAA"] = {"sid": "pead", "since": "2027-01-11", "days": 0}
e.open = {"AAA": dict(sid="pead", side=1, qty=46, exit_tm=None, daily=True)}
closed = []; e.close = lambda sym, why: (closed.append(sym), e.open.pop(sym, None))
e.tc = TC(); e.cfg["flatten"] = "15:58"
e.time_exits(15 * 60 + 59)
check("safety flatten closes stray ZZZ", "ZZZ" in closed)
check("safety flatten keeps PEAD hold AAA", "AAA" not in closed and "AAA" in e.open)
# load_pead without pead strategy is a no-op
e2 = bf_live.Engine.__new__(bf_live.Engine); e2.cfg = {"strategies": [{"id": "m", "kind": "mrd", "symbols": ["QQQ"]}]}; e2.today = T
e2.load_pead(); check("no pead strategy -> no earnings fetch", e2.releases == {})
# 12 Dec 2026 pm: sizing tilt (strong = gap >= 10% or surprise >= 10%)
import pead as _pd
P = {"w": 0.10, "w_weak": 0.05, "strong_gap": 0.10, "strong_sp": 10.0}
check("weight: gap 12% -> strong 10%", _pd.weight(112, 100, 2.0, P) == 0.10)
check("weight: surprise 15% -> strong 10%", _pd.weight(106, 100, 15.0, P) == 0.10)
check("weight: gap 6%, surprise 4% -> weak 5%", _pd.weight(106, 100, 4.0, P) == 0.05)
check("weight: no w_weak -> unchanged 10%", _pd.weight(106, 100, 4.0, {"w": 0.10}) == 0.10)
check("weight: bad prices -> full w (never crashes)", _pd.weight(106, None, 4.0, P) == 0.10)
# 12 Dec 2026 pm: load_releases retries failed names once (fake yfinance)
import types as _ty, pandas as _pd2
calls = {}
class _T:
    def __init__(s, sym): s.sym = sym
    def get_earnings_dates(s, limit=8):
        calls[s.sym] = calls.get(s.sym, 0) + 1
        if s.sym == "FLAKY" and calls[s.sym] == 1: raise RuntimeError("429")
        if s.sym == "EMPTY" and calls[s.sym] == 1: return None          # 13 Dec 2026: yfinance's silent miss
        if s.sym == "NONE": return None
        idx = _pd2.DatetimeIndex([_pd2.Timestamp("2027-01-11 16:00", tz="America/New_York")])
        return _pd2.DataFrame({"Surprise(%)": [5.0]}, index=idx)
sys.modules["yfinance"] = _ty.SimpleNamespace(Ticker=_T)
r = _pd.load_releases(["OK1", "FLAKY"], date(2027, 1, 12), log=lambda *a: None)
check("load_releases: flaky name retried and loaded", "FLAKY" in r and "OK1" in r and calls["FLAKY"] == 2)
calls.clear(); _logs = []
r = _pd.load_releases(["OK1", "EMPTY", "NONE"], date(2027, 1, 12), log=lambda *a: _logs.append(" ".join(map(str, a))))
check("load_releases: empty (None) result retried and loaded", "EMPTY" in r and calls["EMPTY"] == 2 and "OK1" in r)
check("load_releases: always-empty name tried twice, skipped, counted", "NONE" not in r and calls["NONE"] == 2 and any("(1 fetch errors)" in l for l in _logs))
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
