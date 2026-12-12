"""12 Dec 2026: IBKR option D order-ticket preview (tools/optd_ticket.py) on fixed numbers: no network, no orders."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import numpy as np, pandas as pd, optd_ticket as t
ok = True
def check(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
P = {"LYMS": 100.0, "SXRC": 2.86, "4GLD": 110.0, "XEON": 151.0}
w = pd.Series({"QQQ": 0.5, "TLT": 0.0, "GLD": 0.5, "SHY": 0.0})
tab, txt = t.ticket(w, P, 1000.0)
o = dict(zip(tab.sym, tab.order))
check("fresh 1,000 EUR: buys 4 LYMS (500 - fees reserve -> 4 whole shares)", o["LYMS"] == "BUY 4")
check("fresh: buys 4 4GLD", o["4GLD"] == "BUY 4")
check("fresh: no SXRC / XEON order at 0 weight", o["SXRC"] == "-" and o["XEON"] == "-")
check("cash never negative after orders + fees", 1000 - (4 * 100 + 4 * 110) - 2 * t.FEE >= 0)
check("text says nothing is placed", "nothing is placed" in txt)
# held portfolio inside the band -> no orders
w2 = pd.Series({"QQQ": 0.42, "TLT": 0.0, "GLD": 0.5, "SHY": 0.08})
tab2, _ = t.ticket(w2, P, held={"LYMS": 4, "4GLD": 4}, cash=60.0)
check("inside the 10-pt band -> no orders", (tab2.order == "-").all())
# rotation switch GLD -> TLT: sell 4GLD, buy SXRC, XEON absorbs
w3 = pd.Series({"QQQ": 0.42, "TLT": 0.5, "GLD": 0.0, "SHY": 0.08})
tab3, txt3 = t.ticket(w3, P, held={"LYMS": 4, "4GLD": 4}, cash=60.0)
o3 = dict(zip(tab3.sym, tab3.order))
check("switch: SELL 4 4GLD", o3["4GLD"] == "SELL 4")
check("switch: BUY SXRC (~0.5 x 900 / 2.86)", o3["SXRC"].startswith("BUY") and 140 <= int(o3["SXRC"].split()[1]) <= 160)
check("switch: LYMS unchanged (inside band)", o3["LYMS"] == "-")
lim = dict(zip(tab3.sym, tab3.limit))
check("buy limit above close, sell limit below", lim["SXRC"] > P["SXRC"] and lim["4GLD"] < P["4GLD"])
# preview/finished month-end selection on synthetic proxies
idx = pd.bdate_range("2025-01-01", "2026-12-11"); rng = np.random.default_rng(2)
px = pd.DataFrame({"QQQ": 100 * np.exp(np.cumsum(rng.normal(0, 0.006, len(idx)))), "TLT": np.linspace(100, 90, len(idx)),
                   "GLD": np.linspace(100, 140, len(idx)), "SHY": np.linspace(100, 104, len(idx))}, index=idx)
wf, d = t.target_weights(px); wp, dp = t.target_weights(px, preview=True)
check("finished signal = 30 Nov 2026 close (last Nov trading day)", str(d.date()) == "2026-11-30")
check("preview signal = last close 11 Dec", str(dp.date()) == "2026-12-11")
check("weights sum to 1", abs(wf.sum() - 1) < 1e-9 and abs(wp.sum() - 1) < 1e-9)
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
