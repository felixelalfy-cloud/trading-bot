"""12 Dec 2026: PEAD shadow (EOD) on synthetic prices."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import numpy as np, pandas as pd, pead_shadow as ps
from datetime import datetime
from zoneinfo import ZoneInfo
NY = ZoneInfo("America/New_York")
ok = True
def check(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
idx = pd.bdate_range("2026-12-01", "2027-03-31")
syms = ["AAA", "BBB", "CCC", "DDD", "SPY"]
C = pd.DataFrame({s: np.full(len(idx), 100.0) for s in syms}, index=idx); O = C.copy()
d = idx.get_loc(pd.Timestamp("2026-12-16"))
# AAA: release 15 Dec after close -> reaction 16 Dec: gap +6%, close > open, beat -> trade
O.iloc[d:, 0] = 106; C.iloc[d:, 0] = 108; O.iloc[d+1:, 0] = 108
# BBB: gap +6% but faded (close < open) -> no trade
O.iloc[d, 1] = 106; C.iloc[d, 1] = 104
# CCC: gap +6%, held, but miss -> no trade
O.iloc[d, 2] = 106; C.iloc[d, 2] = 107
# DDD: release before the start -> ignored
rel = {"AAA": [(datetime(2026, 12, 15, 16, 0, tzinfo=NY), 12.0)],   # strong (>= 10%): the live pead sleeve trades strong events only since 17 Dec 2026
       "BBB": [(datetime(2026, 12, 15, 16, 0, tzinfo=NY), 5.0)],
       "CCC": [(datetime(2026, 12, 15, 16, 0, tzinfo=NY), -2.0)],
       "DDD": [(datetime(2026, 12, 1, 16, 0, tzinfo=NY), 9.0)]}
t, cands = ps.trades(O, C, rel, "2026-12-14")
check("one trade (AAA)", len(t) == 1 and t.sym.iloc[0] == "AAA")
check("entry on the reaction day", t.entry.iloc[0] == pd.Timestamp("2026-12-16").date())
check("exit 40 trading days later", t.exit.iloc[0] == idx[d + 40].date())
check("return = flat after entry minus 0.1% cost", abs(t.ret.iloc[0] - (-0.001)) < 1e-9)
check("faded gap and miss are logged as no-trade", sum(1 for c in cands if not c["ok"]) == 2)
# max_open: 6 qualifying names on one day -> only 5 trades
C2 = pd.DataFrame({f"S{i}": np.full(len(idx), 100.0) for i in range(6)}, index=idx); C2["SPY"] = 100.0
O2 = C2.copy()
for i in range(6): O2.iloc[d:, i] = 106; C2.iloc[d:, i] = 108; O2.iloc[d+1:, i] = 108
rel2 = {f"S{i}": [(datetime(2026, 12, 16, 8, 0, tzinfo=NY), 3.0)] for i in range(6)}
t2, _ = ps.trades(O2, C2, rel2, "2026-12-14")
check("max 5 open", len(t2) == 5)
check("pre-noon release reacts the same day", (t2.entry == pd.Timestamp("2026-12-16").date()).all())
px = pd.concat({"Open": O, "Close": C}, axis=1)
check("report string", "PEAD shadow" in ps.report(px, rel, "2026-12-14"))
_h = pd.DataFrame({"w": [0.1, 0.05], "excess": [0.02, -0.01]})
check("hedged P&L = 50k x w x excess (+100 - 25 = +75)", "P&L +75 USD" in ps.hedged_line(_h))
_g = pd.DataFrame({"gap": [0.12, 0.06, 0.07], "excess": [0.05, -0.01, 0.01]})
check("big-gap line splits trades at 10% gap", "gap >= 10%: 1 trades, mean excess +5.00%" in ps.biggap_line(_g) and "gap 5-10%: 2 trades, mean excess +0.00%" in ps.biggap_line(_g))
check("trades carry the gap", abs(t.gap.iloc[0] - 0.06) < 1e-9)
check("report shows the big-gap line", "big-gap check" in ps.report(px, rel, "2026-12-14"))
check("report shows the hedged line", "SPY short" in ps.report(px, rel, "2026-12-14"))
_t = pd.DataFrame({"sym": ["A"] * 15 + ["W"] * 6, "exit": ["x"] * 21, "excess": [0.005] * 21})
_l = ps.decision_line(_t, {"A": 0, "W": 1})
check("decision line: 21 closed, mean +0.5% -> rule hit for all PEAD", "pead 15 closed" in _l and "peadw 6 closed" in _l and "RULE HIT -> set off: true on pead+peadw" in _l)
check("decision line: too early with few trades", "too early" in ps.decision_line(_t.iloc[:5], {"A": 0}))
check("decision line: no trades", "no trades yet" in ps.decision_line(_t.iloc[:0], {}))
tdays = [d.date() for d in pd.bdate_range("2026-12-14", periods=10)]
tab = ps.upcoming_table([(datetime(2026, 12, 14, 16, 0, tzinfo=NY), "ORCL", "pead"), (datetime(2026, 12, 17, 8, 0, tzinfo=NY), "GIS", "pead")], tdays)
check("upcoming: after-close release reacts next day", "| ORCL | pead | Tue 15 Dec |" in tab)
check("upcoming: pre-market release reacts same day", "| GIS | pead | Thu 17 Dec |" in tab)
check("upcoming: empty", "No PEAD" in ps.upcoming_table([], tdays))
# daily(): AAA bought at 108 on 16 Dec, flat after -> only the entry cost; a +10% day while held counts 10% x 10%
C3 = C.copy(); C3.iloc[d + 3:, 0] = 108 * 1.1
t3, _ = ps.trades(O, C3, rel, "2026-12-14")
dr = ps.daily(t3, C3)
check("daily: entry cost on the entry day", abs(dr.iloc[d] + 0.10 * ps.COST) < 1e-12)
check("daily: +10% day while held -> +1% of the account", abs(dr.iloc[d + 3] - 0.01) < 1e-9)
check("daily: nothing after the exit", abs(dr.iloc[d + 41:].sum()) < 1e-12)
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
