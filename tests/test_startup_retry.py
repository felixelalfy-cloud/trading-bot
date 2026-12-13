"""13 Dec 2026 (run G): a transient Alpaca error at engine startup must not kill the day. main() retries startup
(fresh engine, max 3 tries); a crash after the main loop started is re-raised at once (no second run that could
double orders)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
os.environ.setdefault("ALPACA_KEY", "x"); os.environ.setdefault("ALPACA_SECRET", "y"); os.environ["BF_DRY"] = "true"
import bf_live
ok = True
def check(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
class E:
    def __init__(self, plan, made): self.plan = plan; made.append(self); self.n = len(made)
    def commit(self, msg): self.committed = msg
    def run(self):
        what = self.plan[self.n - 1]
        if what == "startup_fail": raise RuntimeError("503 get_clock")
        if what == "loop_fail": self.started = True; raise RuntimeError("crash in loop")
        return what
def go(plan):
    made, waits = [], []
    try:
        e, r = bf_live.run_with_retry(lambda: E(plan, made), sleep=waits.append)
        return r, len(made), waits, None
    except RuntimeError as x:
        return None, len(made), waits, x
r, n, w, x = go(["startup_fail", "handover"])
check("one startup failure -> 2nd try runs, result returned", r == "handover" and n == 2 and w == [60])
r, n, w, x = go(["startup_fail", "startup_fail", "done"])
check("two startup failures -> 3rd try, waits 60 then 180", r == "done" and n == 3 and w == [60, 180])
r, n, w, x = go(["startup_fail"] * 3)
check("three startup failures -> raise after 3 tries", x is not None and n == 3)
r, n, w, x = go(["loop_fail", "done"])
check("crash after the loop started -> re-raised at once, no 2nd engine", x is not None and n == 1 and w == [])
r, n, w, x = go(["done"])
check("normal run -> one engine, no wait", r == "done" and n == 1 and w == [])
check("engine marks started right before the main loop", "self.started = True" in open(bf_live.__file__).read())
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
