"""18 Nov 2026 - losing-streak brake and winning-streak boost."""
import os, sys
os.environ.setdefault("ALPACA_KEY", "test"); os.environ.setdefault("ALPACA_SECRET", "test")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from claude_bot import size_mult_from_history as f
fails = 0
def check(name, got, want):
    global fails
    ok = got[0] == want; fails += not ok
    print(("PASS " if ok else "FAIL ") + name, got[0], got[1])
check("today's history (-535 last 5) -> brake", f([-10.1, 0, 562.5, -760.5, -711.1, 374.39]), 0.5)
check("flat -> 1.0", f([10, -20, 5]), 1.0)
check("one +$300 day -> no boost", f([0]*10 + [300]), 1.0)
check("+1,200 over 20 days, last 5 positive -> 1.25", f([60]*20), 1.25)
check("+3,000 over 20 days -> 1.5", f([150]*20), 1.5)
check("+3,000 but last 5 negative -> 1.0", f([300]*15 + [-50]*5), 1.0)
check("never above 1.5", f([1000]*20), 1.5)
print("ALL PASS" if not fails else f"{fails} FAIL"); sys.exit(1 if fails else 0)
