"""11 Dec 2026: switching to a NEW Alpaca paper account (new keys) must restart the virtual 50k ledger."""
import os, sys, types
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
os.environ.setdefault("ALPACA_KEY", "x"); os.environ.setdefault("ALPACA_SECRET", "y")
import bf_live
from datetime import date

class TC:
    def __init__(self, num, eq): self.a = types.SimpleNamespace(account_number=num, equity=str(eq))
    def get_account(self): return self.a

def eng(ledger, tc):
    e = bf_live.Engine.__new__(bf_live.Engine)
    e.cfg = {"virtual_equity": 50000}; e.ledger = ledger; e.today = date(2026, 12, 11); e.tc = tc
    return e

ok = True
def check(name, cond):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name)

L = {"start_equity": 50000.0, "realized": 0.0, "days": {}, "open_daily": {}}
e = eng(L, TC("OLD1", 94759.81)); v = e.equity()
check("empty ledger: baseline = real equity, virtual 50k", abs(v - 50000) < 1e-6 and e.ledger["account"] == bf_live.acct_hash("OLD1") and "OLD1" not in str(e.ledger))
e.ledger["days"]["2026-12-11"] = 123.0
e.tc = TC("OLD1", 94859.81)
check("same account: +100 shows up", abs(e.equity() - 50100) < 1e-6 and e.ledger["days"])
e.tc = TC("NEW2", 50000.0); v = e.equity()
check("new account: fresh ledger at 50k", abs(v - 50000) < 1e-6 and e.ledger["account"] == bf_live.acct_hash("NEW2") and not e.ledger["days"])
e.tc = TC("NEW2", 50250.0)
check("new account: +250 after fresh start", abs(e.equity() - 50250) < 1e-6)
L2 = {"start_equity": 50000.0, "realized": 5.0, "days": {"2026-12-11": 5.0}, "open_daily": {}, "account": "OLD1", "baseline_equity": 50000.0}
e = eng(L2, TC("OLD1", 50005.0)); v = e.equity()
check("raw account id in old ledger: migrated to hash, ledger kept", abs(v - 50005) < 1e-6 and e.ledger["days"] and e.ledger["account"] == bf_live.acct_hash("OLD1"))
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
