"""12 Dec 2026: IBKR option D order-ticket preview (tools/optd_ticket.py) on fixed numbers: no network, no orders."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import numpy as np, pandas as pd, optd_ticket as t
ok = True
def check(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
P = {"LYMS": 100.0, "IS04": 2.86, "4GLD": 110.0, "XEON": 151.0}
w = pd.Series({"QQQ": 0.5, "TLT": 0.0, "GLD": 0.5, "SHY": 0.0})
tab, txt = t.ticket(w, P, 1000.0)
o = dict(zip(tab.sym, tab.order))
check("fresh 1,000 EUR: buys 4 LYMS (500 - fees reserve -> 4 whole shares)", o["LYMS"] == "BUY 4")
check("fresh: buys 4 4GLD", o["4GLD"] == "BUY 4")
check("fresh: no IS04 / XEON order at 0 weight", o["IS04"] == "-" and o["XEON"] == "-")
check("cash never negative after orders + fees", 1000 - (4 * 100 + 4 * 110) - 2 * t.FEE >= 0)
check("text says nothing is placed", "nothing is placed" in txt)
# held portfolio inside the band -> no orders
w2 = pd.Series({"QQQ": 0.42, "TLT": 0.0, "GLD": 0.5, "SHY": 0.08})
tab2, _ = t.ticket(w2, P, held={"LYMS": 4, "4GLD": 4}, cash=60.0)
check("inside the 10-pt band -> no orders", (tab2.order == "-").all())
# rotation switch GLD -> TLT: sell 4GLD, buy IS04, XEON absorbs
w3 = pd.Series({"QQQ": 0.42, "TLT": 0.5, "GLD": 0.0, "SHY": 0.08})
tab3, txt3 = t.ticket(w3, P, held={"LYMS": 4, "4GLD": 4}, cash=60.0)
o3 = dict(zip(tab3.sym, tab3.order))
check("switch: SELL 4 4GLD", o3["4GLD"] == "SELL 4")
check("switch: BUY IS04 (~0.5 x 900 / 2.86)", o3["IS04"].startswith("BUY") and 140 <= int(o3["IS04"].split()[1]) <= 160)
check("switch: LYMS unchanged (inside band)", o3["LYMS"] == "-")
lim = dict(zip(tab3.sym, tab3.limit))
check("buy limit above close, sell limit below", lim["IS04"] > P["IS04"] and lim["4GLD"] < P["4GLD"])
# preview/finished month-end selection on synthetic proxies
idx = pd.bdate_range("2025-01-01", "2026-12-11"); rng = np.random.default_rng(2)
px = pd.DataFrame({"QQQ": 100 * np.exp(np.cumsum(rng.normal(0, 0.006, len(idx)))), "TLT": np.linspace(100, 90, len(idx)),
                   "GLD": np.linspace(100, 140, len(idx)), "SHY": np.linspace(100, 104, len(idx))}, index=idx)
wf, d = t.target_weights(px); wp, dp = t.target_weights(px, preview=True)
check("finished signal = 30 Nov 2026 close (last Nov trading day)", str(d.date()) == "2026-11-30")
check("preview signal = last close 11 Dec", str(dp.date()) == "2026-12-11")
check("weights sum to 1", abs(wf.sum() - 1) < 1e-9 and abs(wp.sum() - 1) < 1e-9)
# 13 Dec 2026 (run G): fractional mode (IBKR fraction-eligible twins XNAS / IS04 / 4GLD / XEON)
PF = {"XNAS": 57.0, "IS04": 2.86, "4GLD": 110.6, "XEON": 151.1}
wf2 = pd.Series({"QQQ": 0.183, "TLT": 0.0, "GLD": 0.0, "SHY": 0.817})
tf, txtf = t.ticket(wf2, PF, 1000.0, frac=True)
of = dict(zip(tf.sym, tf.order)); sh = dict(zip(tf.sym, tf.target_sh))
check("fractional: uses XNAS / IS04 symbols", list(tf.sym) == ["XNAS", "IS04", "4GLD", "XEON"])
check("fractional: Nasdaq leg within 1 pt of the 18.3% target", abs(sh["XNAS"] * 57.0 / 1000 - 0.183) < 0.01 and of["XNAS"].startswith("BUY 3.1"))
check("fractional: cash left < 1% (+ fee reserve)", 1000 - sum(sh[k] * PF[k] for k in PF) < 10 + 4 * t.FEE)
check("fractional: text says fractional", "fractional shares" in txtf)
tw_, _ = t.ticket(wf2, {"LYMS": 100.0, "IS04": 2.86, "4GLD": 110.6, "XEON": 151.1}, 1000.0)
check("whole shares (default) unchanged: BUY 1 LYMS", dict(zip(tw_.sym, tw_.order))["LYMS"] == "BUY 1")


# 17 Dec 2026 (run J): optd_shadow.download retries when yfinance drops a symbol (seen: SHY 'database is locked')
import types as _types
_calls = {"n": 0}
def _fake_dl(syms, **kw):
    _calls["n"] += 1
    idx = pd.date_range("2026-01-01", periods=5, freq="B")
    cols = list(syms) if _calls["n"] > 1 else list(syms)[:-1]
    return {"Close": pd.DataFrame({c: np.arange(5.0) + 1 for c in cols}, index=idx)}
sys.modules["yfinance"] = _types.SimpleNamespace(download=_fake_dl)
import time as _time; _sleep = _time.sleep; _time.sleep = lambda s: None
_c = t.o.download(["QQQ", "TLT", "GLD", "SHY"], start="2025-01-01")
_time.sleep = _sleep
check("download retries until all symbols are present", list(_c.columns) == ["QQQ", "TLT", "GLD", "SHY"] and _calls["n"] == 2)

# 17 Dec 2026 (run M): order day = first Xetra trading day after the month-end signal (Xetra shut 24/25/31 Dec, Good Fri, Easter Mon)
check("Xetra day after 31 Dec 2026 = Mon 4 Jan 2027", t.next_xetra_day("2026-12-31") == pd.Timestamp("2027-01-04"))
check("Xetra day after 25 Mar 2027 skips Good Friday + Easter Monday", t.next_xetra_day("2027-03-25") == pd.Timestamp("2027-03-30"))
check("Xetra day after 30 Nov 2026 = 1 Dec", t.next_xetra_day("2026-11-30") == pd.Timestamp("2026-12-01"))
check("Dec 2026 decision day = Thu 31 Dec (NYSE open)", t.month_end_day("2026-12-17") == pd.Timestamp("2026-12-31"))
check("Dec 2027 decision day = Fri 31 Dec 2027", t.month_end_day("2027-12-02") == pd.Timestamp("2027-12-31"))
check("Jan 2027 decision day = Fri 29 Jan", t.month_end_day("2027-01-05") == pd.Timestamp("2027-01-29"))
_raw = pd.DataFrame({"XNAS.DE": [1.0, 2.0, np.nan, np.nan], "XEON.DE": [1.0, 2.0, 3.0, 4.0]}, index=pd.to_datetime(["2026-12-07", "2026-12-08", "2026-12-14", "2026-12-15"]))
check("stale price warning names the stale twin only", "XNAS.DE last 08 Dec" in t.stale_warning(_raw, "2026-12-15") and "XEON" not in t.stale_warning(_raw, "2026-12-15"))
_h = pd.DataFrame({"XEON.DE": [1.0]}, index=pd.to_datetime(["2026-12-23"]))
check("no false stale alarm over Christmas (23 Dec -> Mon 28 Dec)", t.stale_warning(_h, "2026-12-28") == "")
_eq = pd.Series({"QQQ": 0.25, "TLT": 0.25, "GLD": 0.25, "SHY": 0.25})
_pe = {"XNAS": 50.0, "IS04": 2.5, "4GLD": 130.0, "XEON": 150.0}
tc, txc = t.ticket(_eq, _pe, held={"XNAS": 3.25, "IS04": 65, "4GLD": 1.25, "XEON": 1.083}, cash=350.0, frac=True)
_v = dict(zip(tc.sym, tc.target_sh))
check("top-up capped at the leg's gap (XNAS not above target)", _v["XNAS"] * 50 <= 0.25 * (162.5 * 4 + 350) + 1)
td, _ = t.ticket(pd.Series({"QQQ": 0.183, "TLT": 0.0, "GLD": 0.0, "SHY": 0.817}), {"XNAS": 57.0, "IS04": 2.86, "4GLD": 110.6, "XEON": 150.0},
                 held={"XNAS": 3.5, "XEON": 6.2}, cash=160.0, frac=True)
_r = td[td.order != "-"].iloc[0]
check("top-up cost at limit + fee <= cash", (_r.target_sh - 6.2) * float(_r.limit) + t.FEE <= 160.0 + 1e-9)
tz, _ = t.ticket(pd.Series({"QQQ": 0.183, "TLT": 0.0, "GLD": 0.0, "SHY": 0.817}), {"XNAS": 57.0, "IS04": 2.86, "4GLD": 110.6, "XEON": 0.0},
                 held={"XNAS": 3.5}, cash=200.0, frac=True)
check("price 0 does not crash the top-up", True)
check("no warning when fresh", t.stale_warning(_raw[["XEON.DE"]], "2026-12-16") == "")
check("Xetra day after 28 Apr 2028 skips 1 May", t.next_xetra_day("2028-04-28") == pd.Timestamp("2028-05-02"))

# 17 Dec 2026 (run M): new money with no band breach -> one buy into the most under-weight leg
wq = pd.Series({"QQQ": 0.183, "TLT": 0.0, "GLD": 0.0, "SHY": 0.817})
ta, _ = t.ticket(wq, PF, held={"XNAS": 3.5, "XEON": 6.2}, cash=160.0, frac=True)
oa = dict(zip(ta.sym, ta.order))
check("top-up 160 EUR, no band breach: exactly one order", sum(v != "-" for v in oa.values()) == 1)
check("top-up goes to the most under-weight leg (XEON, ~123 EUR short, capped at the gap)", oa["XEON"].startswith("BUY 0.8"))
tb, _ = t.ticket(wq, PF, held={"XNAS": 3.5, "XEON": 6.2}, cash=100.0, frac=True)
check("cash below 150 EUR: no top-up order", all(v == "-" for v in tb.order))
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
