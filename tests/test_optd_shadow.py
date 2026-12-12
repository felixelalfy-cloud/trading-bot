"""12 Dec 2026: option D shadow (IBKR candidate) on synthetic prices: weights, band, costs."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import numpy as np, pandas as pd, optd_shadow as o
ok = True
def check(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
idx = pd.bdate_range("2025-01-01", "2026-12-31")
rng = np.random.default_rng(1)
qqq = 100 * np.exp(np.cumsum(rng.normal(0, 0.0063, len(idx))))      # ~10% vol -> Nasdaq part fully invested (15% target)
px = pd.DataFrame({"QQQ": qqq, "TLT": np.linspace(100, 80, len(idx)), "GLD": np.linspace(100, 130, len(idx)), "SHY": np.linspace(100, 104, len(idx))}, index=idx)
T = o.weights(px)
w = T.iloc[-1]
check("low vol -> Nasdaq part 50%", abs(w.QQQ - 0.5) < 1e-9)
check("GLD up, TLT down -> rotation in GLD", w.GLD == 0.5 and w.TLT == 0)
check("weights sum to 1", abs(T.sum(axis=1) - 1).max() < 1e-9)
r, W, q = o.run(px, "2026-01-02")
check("returns exist and costs keep them finite", len(r) > 200 and np.isfinite(r).all())
check("report string", "Option D shadow since" in o.report(px, "2026-01-02"))
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
