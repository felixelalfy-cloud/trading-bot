"""12 Dec 2026: core shadow (MRD + 0.5 ROT from EOD data) on synthetic prices."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import numpy as np, pandas as pd, core_shadow as cs
ok = True
def check(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
idx = pd.bdate_range("2025-06-02", "2027-02-26")
rng = np.random.default_rng(3); n = len(idx)
C = pd.DataFrame({s: 100 * np.exp(np.cumsum(rng.normal(0.0004, 0.012, n))) for s in cs.MRD}, index=idx)
C["TLT"] = np.linspace(100, 90, n); C["IAU"] = np.linspace(100, 140, n)
H = C * 1.01; L = C * 0.99
# force a deep low close on one day for QQQ -> IBS 0 -> MRD on
d0 = pd.Timestamp("2027-01-05"); L.loc[d0, "QQQ"] = C.loc[d0, "QQQ"]; H.loc[d0, "QQQ"] = C.loc[d0, "QQQ"] * 1.02
w = cs.weights(C, H, L, "2026-12-14")
check("nothing before start", w.loc[:"2026-12-11"].abs().sum().sum() == 0)
check("MRD QQQ on at an IBS-0 close (1/3)", abs(w.loc[d0, "QQQ"] - 1/3) < 1e-9)
check("ROT picks IAU (rising) at 0.5 from the first day", w.loc["2026-12-14", "IAU"] == 0.5 and w.loc["2026-12-14", "TLT"] == 0)
check("ROT never holds the falling TLT", w["TLT"].max() == 0)
r, _ = cs.run(C, H, L, "2026-12-14")
check("returns start the day after start and are finite", r.index[0] > pd.Timestamp("2026-12-14") and np.isfinite(r).all())
px = pd.concat({"Close": C, "High": H, "Low": L}, axis=1)
check("report string", "Core shadow" in cs.report(px, "2026-12-14"))
check("report before start", "no data yet" in cs.report(px, "2027-12-01"))
check("band OK on a flat path", cs.band_status(pd.Series([0.001] * 30)).startswith("M4 band") and "OK" in cs.band_status(pd.Series([0.001] * 30)))
check("band STOP at -15% in month 1", "STOP" in cs.band_status(pd.Series([-0.01] * 17)))
check("band OK at -15% in month 5 (limit -15.7%)", "OK" in cs.band_status(pd.Series([-0.01] * 16 + [0.0] * 90)))
check("band empty", "no data" in cs.band_status(pd.Series([], dtype=float)))
# 13 Dec 2026: tme sleeve shadow
C2 = C.copy(); C2["VGLT"] = 100.0
jan = C2.loc["2027-01"].index
C2.loc[jan[-3]:, "VGLT"] = 101.0    # +1% on the 3rd-last trading day of Jan (inside the window: return days = last 3)
C2.loc[jan[-1] + pd.Timedelta(days=1):, "VGLT"] = 101.0
t = cs.tme_run(C2, "2026-12-14")
check("tme earns 0.5 x 1% on the window day (minus entry cost)", abs(t.loc[jan[-3]] - (0.005 - 0.5 * 0.0003)) < 1e-12)
check("tme flat outside the window (exit cost of Dec on 1st Jan day)", t.loc[jan[-4]] == 0 and abs(t.loc[jan[1]:jan[-4]]).sum() == 0 and abs(t.loc[jan[0]] + 0.5 * 0.0003) < 1e-12)
check("tme pays cost on entry and exit only", abs(t.loc[jan[-3]:jan[-1]].sum() - (0.005 - 0.5 * 0.0003)) < 1e-12)
px2 = pd.concat({"Close": C2, "High": C2 * 1.01, "Low": C2 * 0.99}, axis=1)
check("report has TME line", "TME shadow" in cs.report(px2, "2026-12-14"))
check("no VGLT -> no tme", len(cs.tme_run(C, "2026-12-14")) == 0)
# 12 Dec 2026: auct sleeve shadow (short SPTL 0.5 over days -4..0 of an auction)
d = pd.bdate_range("2027-01-04", "2027-01-20"); sp = pd.Series(25.0, index=d); sp.loc[pd.Timestamp("2027-01-12")] = 25.25; sp.loc["2027-01-13":] = 25.25
C3 = pd.DataFrame({"SPTL": sp})
a = cs.auct_run(C3, "2027-01-01", dates=["2027-01-13"])
check("auct: window 7..13 Jan, entry cost on 7 Jan", abs(a.loc["2027-01-07"] + 0.5 * 0.0003) < 1e-12 and a.loc["2027-01-06"] == 0)
check("auct: short loses 0.5 x 1% on the +1% day", abs(a.loc["2027-01-12"] + 0.005) < 1e-12)
check("auct: exit cost the day after the auction, flat after", abs(a.loc["2027-01-14"] + 0.5 * 0.0003) < 1e-12 and a.loc["2027-01-15":].abs().sum() == 0)
check("no SPTL -> no auct", len(cs.auct_run(C, "2026-12-14")) == 0)
check("auct reads the real dates file", isinstance(cs.auct_run(C3, "2027-01-01"), pd.Series))
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
