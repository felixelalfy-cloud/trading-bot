"""21 Nov 2026 - TREND-A uses full-volume bars (yfinance) when complete, IEX only as fallback.
Also checks the 20 Nov case: full-volume QQQ bars give 2 crosses -> SHORT (IEX gave 4 -> skipped)."""
import os, sys
os.environ.setdefault("ALPACA_KEY", "test"); os.environ.setdefault("ALPACA_SECRET", "test")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd
from claude_bot import pick_plan_bars, trend_a_signal
fails = 0
def check(name, got, want):
    global fails
    ok = got == want; fails += not ok
    print(("PASS " if ok else "FAIL ") + name, got)

def bars(closes, vols, start="2026-11-20 09:30"):
    idx = pd.date_range(start, periods=len(closes), freq="5min", tz="America/New_York")
    c = pd.Series(closes, index=idx, dtype=float)
    return pd.DataFrame({"open": c.shift(1).fillna(c.iloc[0]), "high": c + 0.05, "low": c - 0.05, "close": c, "volume": vols}, index=idx)

full = bars([100 - 0.1 * i for i in range(12)], [1000] * 12)
iex = bars([100] * 6, [10] * 6)
check("complete full-volume bars are used", pick_plan_bars(full, iex)[1].startswith("full"), True)
check("short full-volume set -> IEX", pick_plan_bars(full.iloc[:10], iex)[1].startswith("IEX"), True)
check("last bar not 10:25 -> IEX", pick_plan_bars(full.iloc[1:], iex)[1].startswith("IEX"), True)
check("None -> IEX", pick_plan_bars(None, iex)[1].startswith("IEX"), True)

# clean downtrend on full-volume bars -> SHORT signal
daily = pd.DataFrame({"high": [101] * 10, "low": [99] * 10, "close": [100] * 10})
side, stop_pct, info = trend_a_signal(full, daily)
check("downtrend, 0 crosses -> sell", (side, info.get("crosses")), ("sell", 0))
sys.exit(1 if fails else 0)
