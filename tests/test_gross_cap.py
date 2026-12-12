"""12 Dec 2026: new entries shrink so total gross exposure stays <= 1.9x equity (Alpaca 2x overnight limit)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
os.environ.setdefault("ALPACA_KEY", "x"); os.environ.setdefault("ALPACA_SECRET", "y"); os.environ["BF_DRY"] = "true"
import bf_live
ok = True
def check(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
class A: equity = "50000"
class P:
    def __init__(s, mv): s.market_value = mv
class TC:
    def __init__(s, mvs): s.mvs = mvs
    def get_account(s): return A()
    def get_all_positions(s): return [P(m) for m in s.mvs]
e = bf_live.Engine.__new__(bf_live.Engine); e.cfg = {}
e.tc = TC([]); check("empty book: full size", e.fit_gross(25000, "rot", "TLT") == 25000)
e.tc = TC(["50000", "16500", "-10000"]); check("76.5k gross -> 18.5k room", abs(e.fit_gross(25000, "rot", "TLT") - 18500) < 1e-6)
e.tc = TC(["95000"]); check("full: 0", e.fit_gross(5000, "pead", "AAPL") == 0)
class Bad:
    def get_account(s): raise RuntimeError("api down")
e.tc = Bad(); check("api error: unchanged (no silent block)", e.fit_gross(5000, "pead", "AAPL") == 5000)
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
