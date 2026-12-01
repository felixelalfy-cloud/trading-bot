"""19 Nov 2026 - per-setup sizing: [weak_S]/[rs] half size, no entries after 13:00 NY; news trades unchanged."""
import os, sys
from datetime import time as t
os.environ.setdefault("ALPACA_KEY", "test"); os.environ.setdefault("ALPACA_SECRET", "test")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from claude_bot import tag_policy as f
fails = 0
def check(name, got, want_mult, want_reject):
    global fails
    ok = got[0] == want_mult and (got[1] is not None) == want_reject; fails += not ok
    print(("PASS " if ok else "FAIL ") + name, got)
check("rs at 09:56 -> off (1 Dec)", f("[rs] RS -3.1, below VWAP", t(9, 56)), 0.0, True)
check("weak_S at 11:57 -> off (1 Dec)", f("[weak_S] weak vs QQQ", t(11, 57)), 0.0, True)
check("rs at 14:55 -> rejected", f("[rs] late", t(14, 55)), 0.0, True)
check("weak_S at 13:00 -> rejected", f("[weak_S] x", t(13, 0)), 0.0, True)
check("news at 14:55 -> unchanged", f("[news] CMS audit", t(14, 55)), 1.0, False)
check("newsreact -> unchanged", f("[newsreact] NVDA fade", t(9, 57)), 1.0, False)
check("felix -> unchanged", f("[felix] my idea", t(10, 0)), 1.0, False)
check("no tag -> unchanged", f("fade at resistance", t(10, 0)), 1.0, False)
check("TREND-A reason -> unchanged", f("rule TREND-A: move -0.4%", t(10, 30)), 1.0, False)
print("ALL PASS" if not fails else f"{fails} FAIL"); sys.exit(1 if fails else 0)
