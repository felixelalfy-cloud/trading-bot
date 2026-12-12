"""12 Dec 2026 pm: IBKR basket shadow (QQQ signal -> stock basket) on synthetic prices."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import numpy as np, pandas as pd, basket_shadow as bs
ok = True
def check(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
idx = pd.bdate_range("2025-06-02", "2027-01-29"); n = len(idx)
C = pd.DataFrame({s: np.linspace(100, 110, n) for s in bs.BASKET + ["QQQ"]}, index=idx); H = C * 1.01; L = C * 0.99
d0 = pd.Timestamp("2027-01-05"); L.loc[d0, "QQQ"] = C.loc[d0, "QQQ"]          # IBS 0 -> signal at d0's close
i = idx.get_loc(d0); C.iloc[i + 1, :4] = C.iloc[i, :4] * 1.02                    # basket +2% next day
r, sig = bs.run(C, H, L, "2026-12-14")
check("signal on at the IBS-0 close", sig.loc[d0] == 1)
check("next day earns the basket +2% minus entry cost", abs(r.loc[idx[i + 1]] - (0.02 - 0.0005)) < 1e-4)
check("no signal before start", sig.loc[:"2026-12-11"].sum() == 0)
px = pd.concat({"Close": C, "High": H, "Low": L}, axis=1)
check("report", "IBKR basket shadow since" in bs.report(px, "2026-12-14"))
check("report before start", "no data yet" in bs.report(px, "2027-12-01"))
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
