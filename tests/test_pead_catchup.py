"""12 Dec 2026 pm: PEAD catch-up when the engine missed the reaction day (research/mission/pead_late.md)."""
import os, sys, types
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
os.environ.setdefault("ALPACA_KEY", "x"); os.environ.setdefault("ALPACA_SECRET", "y")
os.environ["BF_DRY"] = "true"
import numpy as np, bf_live
from datetime import date, datetime
from zoneinfo import ZoneInfo
NY = ZoneInfo("America/New_York")
ok = True
def check(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
TODAY, PREV = date(2026, 12, 15), date(2026, 12, 14)
P = {"gap": 0.05, "w": 0.10, "w_weak": 0.05, "strong_gap": 0.10, "strong_sp": 10.0}
def eng(days, o_prev, c_prev, c_prev2=100.0, last=PREV):
    e = bf_live.Engine.__new__(bf_live.Engine)
    e.today = TODAY; e._tdays = [date(2026, 12, d) for d in (10, 11, 14, 15, 16, 17)]
    e.ledger = {"days": {d: 0.0 for d in days}}
    e.daily_close = {"AAA": np.array([99.0, c_prev2, c_prev])}; e.daily_open = {"AAA": np.array([99.0, 100.0, o_prev])}
    e.daily_last = {"AAA": last}; return e
rel = datetime(2026, 12, 11, 16, 30, tzinfo=NY)        # Fri after close -> reaction Mon 14 Dec (= PREV)
e = eng(["2026-12-11"], 112.0, 115.0)                   # missed Mon; gap +12%, held -> strong
okc, why, w = e.pead_catchup("AAA", rel, 3.0, P)
check("missed reaction day + strong gap -> catch-up buy 10%", okc and w == 0.10 and "CATCH-UP" in why)
e = eng(["2026-12-11"], 106.0, 108.0)                   # gap 6%, surprise 3% -> weak
okc, why, w = e.pead_catchup("AAA", rel, 3.0, P)
check("missed + weak event -> no", not okc and "weak" in why)
okc, why, w = e.pead_catchup("AAA", rel, 12.0, P)
check("missed + big beat (12%) -> strong -> buy", okc and w == 0.10)
e = eng(["2026-12-11", "2026-12-14"], 112.0, 115.0)     # engine ran Mon -> no catch-up
okc, why, w = e.pead_catchup("AAA", rel, 3.0, P)
check("engine ran on the reaction day -> no catch-up", not okc and "not today" in why)
e = eng(["2026-12-11"], 112.0, 111.0)                   # gap faded by the close
okc, why, w = e.pead_catchup("AAA", rel, 3.0, P)
check("missed + gap faded at the close -> no", not okc and "faded" in why)
e = eng(["2026-12-11"], 112.0, 115.0, last=date(2026, 12, 11))   # bar of the reaction day missing
okc, why, w = e.pead_catchup("AAA", rel, 3.0, P)
check("reaction-day bar missing -> no", not okc)
e = eng(["2026-12-11"], 112.0, 115.0)
okc, why, w = e.pead_catchup("AAA", datetime(2026, 12, 9, 16, 30, tzinfo=NY), 3.0, P)
check("older release (reaction 10 Dec) -> no, silent", not okc and "not today" in why)
okc, why, w = e.pead_catchup("AAA", rel, 3.0, dict(P, catchup=False))
check("catchup off in config -> no", not okc)
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
