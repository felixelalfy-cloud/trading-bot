"""26 Nov 2026 - swing_audit rules sim on synthetic data (no network). Run: python tests/test_swing_audit.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import numpy as np, pandas as pd
import swing_audit as sa
fails = 0
def check(n, c, d=""):
    global fails; fails += (not c); print(f"{'PASS' if c else 'FAIL'}  {n}  {d}")
idx = pd.bdate_range("2024-01-01", periods=260)
up = pd.Series(np.linspace(100, 150, 260), index=idx)
d = pd.DataFrame({"Close": up, "High": up * 1.005, "Low": up * 0.995})
# small daily wiggle so vol > 0
d["Close"] = d.Close * (1 + 0.004 * np.sin(np.arange(260)))
d["High"] = d[["Close", "High"]].max(axis=1); d["Low"] = d[["Close", "Low"]].min(axis=1)
t = sa.target(d)
check("1 uptrend, calm: core > 0, capped at 1 without boost", 0 < t.iloc[-1] <= 1.0, f"{t.iloc[-1]:.2f}")
d2 = d.copy(); d2.iloc[-1, d2.columns.get_loc("Close")] = d2.Low.iloc[-1]   # close at the day low -> IBS 0
t2 = sa.target(d2)
check("2 close at the low -> IBS boost +1", abs(t2.iloc[-1] - min(2.0, sa.target(d2, boost=0).iloc[-1] + 1)) < 1e-9, f"{t2.iloc[-1]:.2f}")
dn = d.iloc[::-1].copy(); dn.index = idx
t3 = sa.target(dn, boost=0)
check("3 downtrend below MA200 -> core 0", t3.iloc[-1] == 0.0, f"{t3.iloc[-1]:.2f}")
check("4 never above 2x", float(sa.target(d2).max()) <= 2.0)
print("\nALL PASS" if not fails else f"\n{fails} FAILED"); sys.exit(1 if fails else 0)
