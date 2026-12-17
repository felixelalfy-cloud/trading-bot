"""13 Dec 2026: CFD engine shadow (tools/cfd_shadow.py) on synthetic prices."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import numpy as np, pandas as pd, cfd_shadow as cf
ok = True
def check(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
idx = pd.bdate_range("2025-06-02", "2027-02-26"); n = len(idx); rng = np.random.default_rng(5)
C = pd.DataFrame({"QQQ": 100 * np.exp(np.cumsum(rng.normal(0.0004, 0.012, n))), "TLT": 100 * np.exp(np.cumsum(rng.normal(0, 0.008, n)))}, index=idx)
H = C * 1.01; L = C * 0.99
d0 = pd.Timestamp("2027-01-05"); L.loc[d0, "QQQ"] = C.loc[d0, "QQQ"]; H.loc[d0, "QQQ"] = C.loc[d0, "QQQ"] * 1.02
lg = cf.legs(C, H, L, ["2027-01-13"], None)
d1 = idx[idx.get_loc(d0) + 1]
check("MRD on the day after an IBS-0 close", lg.loc[d1, "mrd"] != 0)
r_q = C["QQQ"].pct_change().loc[d1]
check("MRD leg = QQQ return - financing - entry cost", abs(lg.loc[d1, "mrd"] - (r_q - (0.065 / 360) * (d1 - d0).days - (1 / 3000 + 0.0001))) < 1e-9)
me = [d for d in idx if d.month == 1 and d.year == 2027][-3:]
check("tme on the last 3 trading days of Jan 2027", all(lg.loc[d, "tme"] != 0 for d in me) and lg.loc[[d for d in idx if d.month == 1 and d.year == 2027][-4], "tme"] == 0)
au_days = idx[(idx >= "2027-01-07") & (idx <= "2027-01-13")]
check("auct short on days -4..0 of the 13 Jan auction", all(lg.loc[d, "auct"] != 0 for d in au_days) and lg.loc["2027-01-06", "auct"] == 0)
check("auct sign = minus TLT return (+ short financing, - entry cost)",
      abs(lg.loc[au_days[1], "auct"] - (-C["TLT"].pct_change().loc[au_days[1]] + (0.04 - 0.025) / 360 * (au_days[1] - au_days[0]).days)) < 1e-9)
px = pd.concat({"Close": C, "High": H, "Low": L}, axis=1)
rep = cf.report(px, "2026-12-14", ff=pd.Series(0.04, index=idx))
check("report string", rep.startswith("CFD engine shadow") and "QQQ" in rep and "mrd" in rep)
check("report shows the MRD+tme-only line", "MRD+tme only" in rep)
check("report before start", "no data yet" in cf.report(px, "2027-12-01", ff=pd.Series(0.04, index=idx)))
# 13 Dec 2026: a running month must not look like its own month-end window
_ix = pd.bdate_range("2026-11-02", "2026-12-11")
_C = pd.DataFrame({"QQQ": 100.0, "TLT": np.linspace(90, 95, len(_ix))}, index=_ix)
_o = cf.legs(_C, _C * 1.01, _C * 0.99, [])
_on = set(_o["tme"][_o["tme"] != 0].index.strftime("%Y-%m-%d"))
check("tme: Nov window 26/27/30 Nov (+ exit cost 1 Dec), nothing in running Dec", _on == {"2026-11-26", "2026-11-27", "2026-11-30", "2026-12-01"})
# 17 Dec 2026 (run M): autocorr insurance scale (m1_mrd_acscale.md)
_t = pd.bdate_range("2020-01-01", periods=400)
_e = np.random.default_rng(7).normal(0, 0.01, 400); _a = np.zeros(400)
for _i in range(1, 400): _a[_i] = 0.5 * _a[_i - 1] + _e[_i]                                            # AR(1) phi 0.5 = trending
_trend = pd.Series(100 * np.cumprod(1 + _a), index=_t)
_rev = pd.Series(100 * np.cumprod(1 + np.r_[0.0, np.tile([0.01, -0.01], 199), 0.01]), index=_t)        # negative autocorr
check("ac_scale: mean-reverting -> x1", cf.ac_scale(_rev).iloc[-1] == 1.0)
check("ac_scale: trending (autocorr > +0.10) -> x0", cf.ac_scale(_trend).iloc[-1] == 0.0)
check("ac_scale: x1 while history < 252 days", cf.ac_scale(_trend).iloc[100] == 1.0)
check("report shows the insured MRD line", "autocorr-insured" in rep)
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
