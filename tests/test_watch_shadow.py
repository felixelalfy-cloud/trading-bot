"""12 Dec 2026: watch-list shadow (tools/watch_shadow.py) on synthetic prices: no network, no orders."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import numpy as np, pandas as pd, watch_shadow as w
ok = True
def check(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
idx = pd.bdate_range("2026-11-02", "2027-02-10")
ung = pd.Series(100.0, index=idx)
for i in range(1, len(idx)):                      # UNG falls 1% every Thursday, flat otherwise
    ung.iloc[i] = ung.iloc[i - 1] * (0.99 if idx[i].weekday() == 3 else 1.0)
flat = pd.Series(100.0, index=idx)
ym = idx.to_period("M"); m = w.last_n_mask(idx)
tip = pd.Series(np.cumprod(np.where(m, 1.002, 1.0)), index=idx) * 100   # +20 bp per window day
C = pd.DataFrame({"UNG": ung, "VNQ": flat, "PFF": flat, "TIP": tip})
T = w.trades(C, "2026-12-14")
u = T["ung_thu"]
check("ung_thu: one trade per Thursday after start", len(u) == sum(1 for d in idx if d.weekday() == 3 and d > pd.Timestamp("2026-12-14")))
check("ung_thu: short earns ~+1% minus 6 bp", abs(u.mean() - (0.01 - 0.0006)) < 1e-9)
t = T["tip_me"]
check("tip_me: Dec + Jan finished, Feb running -> 2 trades", len(t) == 2)
check("tip_me: 3 days x 20 bp minus costs", abs(t.iloc[0] - (1.002 ** 3 - 1 - 0.0006)) < 1e-9)
check("reit_me: flat prices -> only costs", abs(T["reit_me"].mean() + 0.0006) < 1e-12)
rep = w.report(C, "2026-12-14")
check("report has 6 rule lines", rep.count("\n- ") == 6 and "ung_thu" in rep and "fomc_safe" in rep and "gld_posthol" in rep)
# 13 Dec 2026: fomc_safe = long GLD+TLT close(-2) -> close(FOMC day); both +1%/day on 26-27 Jan 2027 (FOMC 27 Jan)
g = pd.Series(100.0, index=idx)
for i in range(1, len(idx)):
    g.iloc[i] = g.iloc[i - 1] * (1.01 if idx[i] in (pd.Timestamp("2027-01-26"), pd.Timestamp("2027-01-27")) else 1.0)
T2 = w.trades(C.assign(GLD=g, TLT=g), "2026-12-14")
f = T2["fomc_safe"]
check("fomc_safe: one trade (27 Jan 2027) inside the test range", len(f) == 1 and f.index[0] == pd.Timestamp("2027-01-27"))
check("fomc_safe: 2 days x 1% minus 6 bp", abs(f.iloc[0] - (1.01 ** 2 - 1 - 0.0006)) < 1e-9)
check("before start -> no trades text", "no finished trade" in w.report(C, "2027-03-01"))
# 17 Dec 2026: mrd_cor1m splits MRD entry days by COR1M vs its trailing 252d median (point-in-time)
ix = pd.bdate_range("2025-01-01", "2027-01-29")
cor = pd.Series(np.where(np.arange(len(ix)) % 2 == 0, 10.0, 30.0), index=ix)     # alternates low / high, median 20
mw = pd.DataFrame({"QQQ": 1/3, "SMH": 0.0, "XLK": 0.0}, index=ix)
Rn = pd.DataFrame({"QQQ": np.where(cor.values > 20, 0.03, -0.03), "SMH": 0.0, "XLK": 0.0}, index=ix)
hi_r, lo_r = w.mrd_cor1m(mw, Rn, cor, "2026-12-14")
check("mrd_cor1m: high days earn +1%, low days -1%", len(hi_r) > 0 and len(lo_r) > 0 and abs(hi_r.mean() - 0.01) < 1e-12 and abs(lo_r.mean() + 0.01) < 1e-12)
check("mrd_cor1m: only days after start", hi_r.index.min() > pd.Timestamp("2026-12-14"))
# 17 Dec 2026: etp_pc_signals flags z > 1 days after start and gives the forward 20d QQQ return
ix2 = pd.bdate_range("2025-06-02", "2027-02-26")
pcr = pd.Series(1.0, index=ix2); spike = (ix2 >= "2027-01-04") & (ix2 <= "2027-01-08"); pcr[spike] = 3.0
pcr = pcr + np.random.default_rng(0).normal(0, 0.01, len(ix2))
qq = pd.Series(np.linspace(100, 120, len(ix2)), index=ix2)
sg, zz = w.etp_pc_signals(pcr, qq, "2026-12-14")
check("etp_pc: signals only in the spike week (+ up to 4 days of 5d mean)", len(sg) > 0 and sg.index.min() >= pd.Timestamp("2027-01-04") and sg.index.max() <= pd.Timestamp("2027-01-14"))
check("etp_pc: forward 20d return positive on a rising line", (sg.fwd.dropna() > 0).all())
# 17 Dec 2026: revised 2027 Fed calendar (12 Nov 2026): Oct 2027 = strategy meeting without decision, no December meeting
check("FOMC list: 7 decision days 2027, no 27 Oct, then 26 Jan 2028", len([d for d in w.FOMC if d[:4] == "2027"]) == 7 and "2027-10-27" not in w.FOMC and w.FOMC[-2:] == ["2027-11-17", "2028-01-26"])
# 17 Dec 2026: gld_posthol = GLD on the first trading day after a weekday closure (e.g. Mon 28 Dec 2026 after Fri 25 Dec)
ixh = pd.bdate_range("2026-12-01", "2027-01-08").drop([pd.Timestamp("2026-12-25"), pd.Timestamp("2027-01-01")])
gc = pd.DataFrame({"GLD": np.linspace(100, 110, len(ixh))}, index=ixh)
gp = w.trades(gc, "2026-12-14")["gld_posthol"]
check("gld_posthol: trades on 28 Dec 2026 and 4 Jan 2027 only", list(gp.index) == [pd.Timestamp("2026-12-28"), pd.Timestamp("2027-01-04")])
check("gld_posthol: return minus 6 bp", abs(gp.iloc[0] - (gc.GLD.pct_change().loc["2026-12-28"] - 0.0006)) < 1e-12)
# 17 Dec 2026: tlt_buyback = TLT on long-end buyback days (dates passed in, no network)
tc = pd.DataFrame({"TLT": np.linspace(80, 84, len(ixh))}, index=ixh)
tb = w.trades(tc, "2026-12-14", ["2026-12-08", "2026-12-17", "2027-01-05", "2026-12-25"])["tlt_buyback"]
check("tlt_buyback: only trading days after start (17 Dec, 5 Jan)", list(tb.index) == [pd.Timestamp("2026-12-17"), pd.Timestamp("2027-01-05")])
check("tlt_buyback: no line without dates", "tlt_buyback" not in w.trades(tc, "2026-12-14"))
# review 17 Dec: a missing non-holiday row (data gap) must not count as a post-holiday day
gap = gc.drop(pd.Timestamp("2026-12-16"))
check("gld_posthol: data gap on 16 Dec is not a holiday", list(w.trades(gap, "2026-12-14")["gld_posthol"].index) == [pd.Timestamp("2026-12-28"), pd.Timestamp("2027-01-04")])
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
