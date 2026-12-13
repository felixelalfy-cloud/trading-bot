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
# 13 Dec 2026: own orders of this run count before the positions endpoint shows them
class PS:
    def __init__(s, sym, mv): s.symbol = sym; s.market_value = mv
class TC2:
    def __init__(s, ps): s.ps = ps
    def get_account(s): return A()
    def get_all_positions(s): return s.ps
e = bf_live.Engine.__new__(bf_live.Engine); e.cfg = {}
e.tc = TC2([PS("TLT", "25000"), PS("QQQ", "16500"), PS("SPTL", "-25000")])
check("no own orders: 66.5k gross -> 28.5k room", abs(e.fit_gross(33000, "mrd", "SMH") - 28500) < 1e-6)
e.closed_syms = {"TLT"}
check("TLT exit sent this run -> its 25k is free again (full 33k)", abs(e.fit_gross(33000, "rot", "IAU") - 33000) < 1e-6)
e.closed_syms = set(); e.pending_gross = {"XLK": 16500.0}
check("XLK entry sent, not yet a position -> counts (28.5k - 16.5k = 12k)", abs(e.fit_gross(33000, "mrd", "SMH") - 12000) < 1e-6)
e.tc = TC2([PS("TLT", "25000"), PS("QQQ", "16500"), PS("SPTL", "-25000"), PS("XLK", "16600")])
check("XLK filled -> counted once via the position (not twice)", abs(e.fit_gross(33000, "mrd", "SMH") - (95000 - 83100)) < 1e-6)
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
