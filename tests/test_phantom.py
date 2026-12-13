"""13 Dec 2026 (run G): ledger records of entries that never became positions (rejected after acceptance) are dropped at
startup if they are from an earlier day and the symbol is not held; auct_last is cleared so the auction catch-up can retry."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
os.environ.setdefault("ALPACA_KEY", "x"); os.environ.setdefault("ALPACA_SECRET", "y"); os.environ["BF_DRY"] = "true"
import bf_live
from datetime import date
ok = True
def check(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
cfg_by = {"pead": {"kind": "pead"}, "auct": {"kind": "auct"}, "rot": {"kind": "rot"}, "tme": {"kind": "tom"}}
def eng():
    e = bf_live.Engine.__new__(bf_live.Engine)
    e.today = date(2026, 12, 16)
    e.ledger = {"open_daily": {
        "AAPL": {"sid": "pead", "since": "2026-12-10", "days": 3},     # held -> keep
        "MSFT": {"sid": "pead", "since": "2026-12-15", "days": 0},     # phantom (rejected yesterday) -> drop
        "SPTL": {"sid": "auct", "since": "2026-12-15", "exit": "2027-01-13"},  # phantom short -> drop + clear auct_last
        "TLT":  {"sid": "rot", "since": "2026-12-16"},                 # entered today, not shown yet -> keep
        "VGLT": {"sid": "tme", "since": "2026-11-24", "exit": "2026-11-30"}},
        "auct_last": {"auct": "2027-01-13"}}
    return e
bf_live.DRY = False
e = eng(); e.prune_phantoms({"AAPL", "VGLT"}, cfg_by); od = e.ledger["open_daily"]
check("held PEAD record kept", "AAPL" in od)
check("phantom PEAD record from yesterday dropped (frees a slot)", "MSFT" not in od)
check("phantom auct short dropped and auct_last cleared", "SPTL" not in od and "auct" not in e.ledger["auct_last"])
check("today's record kept even if not shown as a position yet", "TLT" in od)
check("held tme record kept", "VGLT" in od)
e = eng(); e.ledger["auct_last"] = {"auct": "2027-01-13"}; e.prune_phantoms({"AAPL", "SPTL", "VGLT", "MSFT"}, cfg_by)
check("nothing dropped when everything is held", len(e.ledger["open_daily"]) == 5 and e.ledger["auct_last"] == {"auct": "2027-01-13"})
bf_live.DRY = True
e = eng(); e.prune_phantoms(set(), cfg_by)
check("DRY (stubbed tests): no pruning", len(e.ledger["open_daily"]) == 5)
check("adopt_open calls prune_phantoms with the held symbols", "self.prune_phantoms({p.symbol for p in positions}, cfg_by)" in open(bf_live.__file__).read())
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
