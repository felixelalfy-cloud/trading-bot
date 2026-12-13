"""12 Dec 2026: bf_scorecard round trips must pair overnight MRD / 40-day PEAD trades across days, by sleeve."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import pandas as pd, bf_scorecard as sc
ok = True
def check(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
f = pd.DataFrame([
    dict(day="2026-12-14", sid="mrd", sym="QQQ", side="buy", qty=10, px=500.0, cid="bf1214-mrd-QQQ-b1"),
    dict(day="2026-12-15", sid="mrd", sym="QQQ", side="sell", qty=10, px=505.0, cid="bf1215-mrd-QQQ-x1"),
    dict(day="2026-12-14", sid="pead", sym="AAPL", side="buy", qty=20, px=200.0, cid="bf1214-pead-AAPL-b2"),
    dict(day="2026-12-16", sid="mrd", sym="QQQ", side="buy", qty=5, px=490.0, cid="bf1216-mrd-QQQ-b1"),
])
rt = sc.round_trips(f)
check("one closed trip (QQQ, +50)", len(rt) == 1 and rt.iloc[0].pnl == 50.0 and rt.iloc[0].sleeve == "mrd")
check("open AAPL PEAD and new QQQ not counted", set(rt.sym) == {"QQQ"})
eq = pd.Series([50000, 50500, 50000.0])
r, dd, sh = sc.stats(eq)
check("stats: ret 0, dd -0.99%", abs(r) < 1e-9 and abs(dd + 0.990) < 0.01)
cl = pd.DataFrame({"QQQ": [499.0, 506.0], "AAPL": [200.0, 201.0]}, index=["2026-12-14", "2026-12-15"])
q = sc.slippage(f.iloc[:3], cl)
check("buy 500 vs close 499 -> +20.0 bp (paid more)", abs(q.iloc[0].bp - 20.04) < 0.05)
check("sell 505 vs close 506 -> +19.8 bp (got less)", abs(q[q.side == "sell"].iloc[0].bp - 19.76) < 0.05)
import numpy as np
dd = pd.DataFrame({"Open": 100.0, "High": np.r_[np.full(209, 101.0), 101.0], "Low": np.r_[np.full(209, 99.0), 95.0],
                   "Close": np.r_[np.linspace(90, 100, 209), 95.5]}, index=[f"d{i:03d}" for i in range(209)] + ["2026-12-14"])
chk = sc.mrd_signal_check({("2026-12-14", "QQQ"): (0.10, 15.0, True)}, {"QQQ": dd})
check("EOD IBS 0.08 -> BUY, matches live BUY", len(chk) == 1 and chk.iloc[0].eod == "BUY" and bool(chk.iloc[0].match))
chk = sc.mrd_signal_check({("2026-12-14", "QQQ"): (0.50, 40.0, False)}, {"QQQ": dd})
check("live no vs EOD BUY -> mismatch flagged", not bool(chk.iloc[0].match))
# 13 Dec 2026: PEAD live gap vs official open gap
dp = pd.DataFrame({"Open": [100.0, 106.0], "Close": [100.0, 107.0]}, index=["2026-12-14", "2026-12-15"])
pg = sc.pead_gap_check({("2026-12-15", "ORCL"): (4.8, False)}, {"ORCL": dp})
check("pead gap: live 4.8 vs official 6.0 -> other side of 5% flagged", len(pg) == 1 and abs(pg.iloc[0].official_gap - 6.0) < 1e-6 and not bool(pg.iloc[0].same_side))
import re as _re, tempfile as _tf
_d = _tf.mkdtemp(); os.makedirs(os.path.join(_d, "logs/bf_live")); _old = sc.ROOT; sc.ROOT = _d
open(os.path.join(_d, "logs/bf_live/2026-12-15.log"), "w").write("15:50:05 PEAD ORCL: gap +6.2%, held, surprise +4.0% -> BUY\n15:50:05 PEAD MU: gap +2.1% < 5% -> no\n15:50:05 PEAD NKE: no EPS surprise yet -> no\n")
lg = sc.pead_live_gaps("2026-12-01"); sc.ROOT = _old
check("pead gap parse: BUY and no lines with a gap", lg == {("2026-12-15", "ORCL"): (6.2, True), ("2026-12-15", "MU"): (2.1, False)})
# 12 Dec 2026 pm: combined engine shadow
import pandas as _p
ix = _p.bdate_range("2026-12-15", periods=3)
cr = _p.Series([0.01, 0.0, -0.005], index=ix); pr = _p.Series([0.0, 0.0, 0.0, 0.0, 0.002, 0.0, 0.0, 0.0], index=_p.bdate_range("2026-12-10", periods=8))
txt = sc.combined_shadow(cr, pr)
check("combined shadow adds core + PEAD on core days", "+0.70%" in txt or "+0.69%" in txt or "+0.71%" in txt)
check("combined shadow empty", "no data" in sc.combined_shadow(None, None))
# 12 Dec 2026: bond regime expectation line (pure function)
_y = pd.Series([4.0 + 0.01 * i for i in range(100)])
check("bond_regime rising", sc.bond_regime(_y)[0] > 0 and "rising" in sc.bond_regime(_y)[1])
check("bond_regime falling", "falling" in sc.bond_regime(_y[::-1].reset_index(drop=True))[1])
check("bond_regime short data", sc.bond_regime(_y.iloc[:10])[0] is None)
import numpy as _np
_rng = _np.random.default_rng(1); _e = _rng.normal(0, 0.01, 400)
_rv = _np.r_[_e[0], _e[1:] - 0.5 * _e[:-1]]; _rt = _np.r_[_e[0], _e[1:] + 0.5 * _e[:-1]]   # MA(1): autocorr ~ -0.4 / +0.4
_ac_v = sc.mrd_autocorr(pd.Series(100 * _np.cumprod(1 + _rv)))
_ac_t = sc.mrd_autocorr(pd.Series(100 * _np.cumprod(1 + _rt)))
check("mrd_autocorr mean-reverting", _ac_v[0] < 0 and "normal" in _ac_v[1])
check("mrd_autocorr trending alarm", _ac_t[0] > 0.1 and "ALARM" in _ac_t[1])
check("mrd_autocorr short data", sc.mrd_autocorr(pd.Series([1.0, 2.0, 3.0]))[0] is None)
# 12 Dec 2026: macro regime line (pure function)
_c = pd.Series([100 * 1.037 ** (i / 12) for i in range(30)]); _w = pd.Series([6700.0] * 30)
_t = sc.macro_regime(_c, _w)
check("macro_regime high CPI + flat BS", "(high)" in _t and "(flat)" in _t and "MRD 0.55/0.64" in _t and "only 0.28" in _t)
_t2 = sc.macro_regime(pd.Series([100 * 1.015 ** (i / 12) for i in range(30)]), pd.Series([6000.0 * 1.002 ** i for i in range(30)]))
check("macro_regime low CPI + growing BS", "(low)" in _t2 and "(growing)" in _t2 and "ROT 0.15/0.45" in _t2)
check("macro_regime short data", "not enough" in sc.macro_regime(_c.iloc[:5], _w))
from datetime import date as _dd
_n, _h = sc.auct_horizon(["2026-12-10", "2027-01-13", "2027-04-13"], _dd(2026, 12, 13))
check("auct_horizon OK far ahead", _n == 121 and "OK" in _h and "2 left" in _h)
check("auct_horizon warns < 45 days", "WARNING" in sc.auct_horizon(["2027-01-13"], _dd(2026, 12, 13))[1])
check("auct_horizon none left", sc.auct_horizon(["2026-12-10"], _dd(2026, 12, 13))[0] is None)
_m, _t = sc.run_coverage(["2026-12-11", "2026-12-14"], "2026-12-11", "2026-12-16", sc.NYSE_HOLIDAYS)
check("run_coverage counts missed weekdays", _m == 2 and "2026-12-15" in _t and "2026-12-16" in _t and "3 of 5"[0] == "3")
check("run_coverage skips Christmas", sc.run_coverage(["2026-12-24", "2026-12-28"], "2026-12-24", "2026-12-28", sc.NYSE_HOLIDAYS)[0] == 0)
_ct, _cx = sc.cap_trims(["15:50:03 gross cap 1.9x: mrd SMH notional 16,667 -> 10,000 (gross now 85,000, equity 50,000)",
                          "15:50:04 gross cap 1.9x: auct SPTL notional 25,000 -> 0 (gross now 95,000, equity 50,000)", "15:50:05 MRD QQQ: IBS 0.20"])
check("cap_trims parses 2 trims, 1 skipped", _ct is not None and len(_ct) == 2 and "2 entries trimmed (1 skipped)" in _cx and "31,667 USD" in _cx)
check("cap_trims none", sc.cap_trims(["x"])[0] is None)
_cal = sc.sleeve_calendar("2026-12-14", ["2027-01-13", "2027-02-11", "2027-02-18"], sc.NYSE_HOLIDAYS, n=60)
check("calendar: tme buy 28 Dec, sell + ROT 31 Dec", "2026-12-28 (Mon): tme BUY VGLT (sell 2026-12-31)" in _cal and "2026-12-31 (Thu): ROT month-end decision" in _cal and "tme SELL VGLT" in _cal)
check("calendar: auct short 6 Jan, cover 13 Jan, Feb 11 rolls", "2027-01-06 (Wed): auct SHORT SPTL (30y auction 2027-01-13)" in _cal and "2027-01-13 (Wed): auct COVER" in _cal and "2027-02-11 (Thu): auct COVER SPTL (auction day) -> rolls" in _cal)
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
