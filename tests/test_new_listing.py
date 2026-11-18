"""18 Nov 2026 - IPO guard: no Claude trades in a stock's first 2 trading days (pure function, no broker)."""
import os, sys
os.environ.setdefault("ALPACA_KEY", "test"); os.environ.setdefault("ALPACA_SECRET", "test")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from claude_bot import new_listing_reason
fails = 0
for n, blocked in [(0, True), (1, True), (2, True), (3, False), (7, False), (None, False)]:
    got = new_listing_reason(n) is not None
    ok = got == blocked; fails += not ok
    print(("PASS " if ok else "FAIL ") + f"{n} daily bars -> blocked {got}")
print("ALL PASS" if not fails else f"{fails} FAIL"); sys.exit(1 if fails else 0)
