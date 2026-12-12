"""12 Dec 2026: eval ENDGAME sizing + settlement (tools/eval_signal.py)."""
import os, sys, datetime as dt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import pandas as pd
import eval_signal as E
ok = True
def check(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
NY = E.NY
check("window 14-18 Dec", E.endgame_on(dt.date(2026, 12, 14)) and E.endgame_on(dt.date(2026, 12, 18)) and not E.endgame_on(dt.date(2026, 12, 11)))
check("3 MNQ fit at 50,192 with 200-pt stop", E.eg_contracts(200, 50192.2) == 3)
check("after one 3-MNQ loss only 2 fit", E.eg_contracts(200, 50192.2 - 3 * 402.4) == 2)
check("125-pt stop -> 5 MNQ (~$1,262 risk)", E.eg_contracts(125, 50192.2) == 5)
check("never above 6 MNQ", E.eg_contracts(50, 52000) == 6)
check("nothing fits at 48,138", E.eg_contracts(200, 48138.18) == 0)
idx = pd.date_range("2026-12-14 10:31", "2026-12-14 15:55", freq="1min", tz=NY)
def bars(path):
    import numpy as np
    c = pd.Series(np.interp(range(len(idx)), [0, len(idx) - 1], path), index=idx)
    return pd.DataFrame({"open": c, "high": c + 1, "low": c - 1, "close": c})
d = {"balance": 50192.2, "trades": [dict(date="2026-12-14", side="BUY", entry=27000.0, pts=200.0, tgt=600.0, n=3, after="10:31")], "status": "open"}
d = E.eg_settle(d, bars=bars([27000, 27700]), today=dt.date(2026, 12, 15))
check("target hit: +3,592.80", abs(d["trades"][0]["pnl"] - (600 * 2 * 3 - 7.2)) < 0.01 and d["status"].startswith("PASSED"))
d2 = {"balance": 50192.2, "trades": [dict(date="2026-12-14", side="BUY", entry=27000.0, pts=200.0, tgt=600.0, n=3, after="10:31")], "status": "open"}
d2 = E.eg_settle(d2, bars=bars([27000, 26700]), today=dt.date(2026, 12, 15))
check("stop hit: -1,207.20, still open", abs(d2["trades"][0]["pnl"] + 1207.2) < 0.01 and d2["status"] == "open")
d3 = {"balance": 50192.2, "trades": [dict(date="2026-12-14", side="SELL", entry=27000.0, pts=200.0, tgt=600.0, n=3, after="10:31")], "status": "open"}
d3 = E.eg_settle(d3, bars=bars([27000, 26900]), today=dt.date(2026, 12, 15))
check("no stop/target: exit 15:55, short +100 pts", abs(d3["trades"][0]["pnl"] - (100 * 2 * 3 - 7.2)) < 0.01)
check("same-day trade not settled", E.eg_settle({"balance": 1, "trades": [dict(date="2026-12-15", side="BUY", entry=1, pts=1, tgt=1, n=1)], "status": "open"}, bars=bars([1, 2]), today=dt.date(2026, 12, 15))["trades"][0].get("done") is None)
s = dict(setup="TREND1030", side="BUY", why="x", endgame=True); o = dict(n=3, pts=200, tgt=600, ticks=800, tgt_ticks=2400, risk=1207)
t, b = E.text(s, o, 27000, dt.datetime(2026, 12, 14, 10, 31, tzinfo=NY))
check("push says PLACE on 758 + exit reminder", t.startswith("ENDGAME - PLACE on 758") and "21:55 Berlin" in b and "UNPROVEN" in t)
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
