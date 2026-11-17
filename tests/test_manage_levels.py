"""17 Nov 2026 - breakeven / trailing / raised target logic (pure function, no broker)."""
import os, sys
os.environ.setdefault("ALPACA_KEY", "test"); os.environ.setdefault("ALPACA_SECRET", "test")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from claude_bot import manage_levels
fails = 0
def check(name, got, want):
    global fails
    ok = got == want; fails += not ok
    print(("PASS " if ok else "FAIL ") + name, got, "" if ok else f"want {want}")
# long, entry 100, stop 98 (R=2)
check("below 1R: nothing", manage_levels(True, 100, 98, 101.5, 98), (None, None))
check("1R: breakeven", manage_levels(True, 100, 98, 102, 98), (100.0, None))
check("1.5R: trail + 4R target", manage_levels(True, 100, 98, 103, 100), (101.0, 108.0))
check("never loosen", manage_levels(True, 100, 98, 103, 102), (None, 108.0))
# short, entry 50, stop 51 (R=1)
check("short 1R", manage_levels(False, 50, 51, 49, 51), (50.0, None))
check("short trail", manage_levels(False, 50, 51, 47, 50), (48.0, 46.0))
print("ALL PASS" if not fails else f"{fails} FAIL"); sys.exit(1 if fails else 0)
