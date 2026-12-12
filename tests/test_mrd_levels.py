"""tests for tools/mrd_levels.py (no network)."""
import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
from mrd_levels import rsi2_last, rsi_trigger, levels

rng = np.random.default_rng(1)
hist = list(100 * np.cumprod(1 + rng.normal(0.0005, 0.01, 300)))
# 1) trigger is the boundary: just below -> RSI2 < 20, just above -> >= 20
t = rsi_trigger(hist)
assert t is not None
assert rsi2_last(hist + [t * 0.999]) < 20 and rsi2_last(hist + [t * 1.001]) >= 20, "trigger not at the boundary"
# 2) matches the engine formula (bf_live.mr_state): pandas ewm alpha 0.5, adjust default
import pandas as pd
cl = pd.Series(hist + [t * 0.99]); d = cl.diff()
up = d.clip(lower=0).ewm(alpha=0.5).mean(); dn = (-d.clip(upper=0)).ewm(alpha=0.5).mean()
assert abs(rsi2_last(hist + [t * 0.99]) - float(100 - 100 / (1 + up.iloc[-1] / dn.iloc[-1]))) < 1e-9
# 3) after a steady fall RSI2 is already low -> trigger above the last close
fall = hist[:-5] + [hist[-6] * (1 - 0.01 * k) for k in range(1, 6)]
assert rsi_trigger(fall) > fall[-1]
# 4) levels(): SMA flag consistent
L = levels(hist)
assert L["rsi_path_live"] == (L["trigger"] > L["sma200"])
uptrend = list(np.linspace(50, 150, 300)); assert levels(uptrend)["rsi_path_live"] is True
down = list(np.linspace(150, 50, 300)); assert levels(down)["rsi_path_live"] is False
print("test_mrd_levels: 4 PASS")
