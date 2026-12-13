"""13 Dec 2026: close() retries when Alpaca still holds the shares for a just-cancelled order ('insufficient qty', 7 Dec log),
and gives up (logs 'close failed') on other errors or after 3 tries."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
os.environ.setdefault("ALPACA_KEY", "x"); os.environ.setdefault("ALPACA_SECRET", "y"); os.environ["BF_DRY"] = "false"
import bf_live
bf_live.DRY = False
bf_live.time.sleep = lambda s: None
ok = True
def check(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
class Pos: qty = "10"
class TC:
    def __init__(s, fails, msg='{"code":40310000,"message":"insufficient qty available for order (requested: 10, available: 0)"}'):
        s.fails = fails; s.msg = msg; s.sent = 0; s.tries = 0
    def get_orders(s, req): return []
    def cancel_order_by_id(s, i): pass
    def get_open_position(s, sym): return Pos()
    def submit_order(s, req):
        s.tries += 1
        if s.tries <= s.fails: raise RuntimeError(s.msg)
        s.sent += 1
def mk(tc):
    e = bf_live.Engine.__new__(bf_live.Engine); e.tc = tc; e.open = {"QQQ": dict(sid="mrd", side=1, qty=10)}; e.n_orders = 0; e.tag = "bft"; return e
e = mk(TC(0)); e.close("QQQ", "t"); check("normal close: 1 order", e.tc.sent == 1 and e.tc.tries == 1 and "QQQ" in e.closed_syms)
e = mk(TC(1)); e.close("QQQ", "t"); check("held qty once -> retry -> sent", e.tc.sent == 1 and e.tc.tries == 2)
e = mk(TC(5)); e.close("QQQ", "t"); check("held qty 3x -> gives up after 3 tries, not marked closed", e.tc.sent == 0 and e.tc.tries == 3 and "QQQ" not in getattr(e, "closed_syms", set()))
e = mk(TC(1, "some other error")); e.close("QQQ", "t"); check("other error -> no retry", e.tc.tries == 1 and e.tc.sent == 0)
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
