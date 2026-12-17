"""17 Dec 2026 (run J): tools/yfdl.py retries when yfinance drops a symbol from a multi-symbol download. No network."""
import os, sys, types
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import numpy as np, pandas as pd
ok = True
def check(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
calls = {"n": 0}
def fake(syms, **kw):
    calls["n"] += 1
    idx = pd.date_range("2026-12-01", periods=4, freq="B")
    cols = list(syms) if calls["n"] >= 3 else list(syms)[:-1]
    frames = {f: pd.DataFrame({c: np.arange(4.0) + 10 for c in cols}, index=idx) for f in ("Open", "High", "Low", "Close")}
    return pd.concat(frames, axis=1)
sys.modules["yfinance"] = types.SimpleNamespace(download=fake)
import yfdl
d = yfdl.full(["QQQ", "TLT", "SHY"], start="2026-01-01", wait=0)
check("full(): retried until SHY present (3 calls)", calls["n"] == 3 and "SHY" in d["Close"].columns)
check("full(): keeps High/Low columns", "High" in d.columns.get_level_values(0) and "Low" in d.columns.get_level_values(0))
calls["n"] = -10
def bad(syms, **kw): raise RuntimeError("boom")
sys.modules["yfinance"] = types.SimpleNamespace(download=bad)
try: yfdl.full(["QQQ"], tries=2, wait=0); raised = False
except RuntimeError: raised = True
check("full(): raises after all tries fail", raised)
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
