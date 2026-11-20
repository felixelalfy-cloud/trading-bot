"""21 Nov 2026 - WITH-THE-MOVE: news trades in the agent's event direction keep X >= 0.75 and skip the brake."""
import os, sys
os.environ.setdefault("ALPACA_KEY", "test"); os.environ.setdefault("ALPACA_SECRET", "test")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from claude_bot import with_move as w
fails = 0
def check(name, got, want):
    global fails
    ok = got == want; fails += not ok
    print(("PASS " if ok else "FAIL ") + name, got)
check("newsreact short on down day", w("[newsreact] chip rout", "sell", 0.45, "down"), True)
check("news long on down day", w("[newsreact] beat", "buy", 0.45, "down"), False)
check("rs short not news", w("[rs] weak", "sell", 0.6, "down"), False)
check("event_risk too low", w("[news] x", "sell", 0.2, "down"), False)
check("felix long on up day", w("[felix] idea", "buy", 0.5, "up"), True)
check("missing data", w("", "sell", None, None), False)
sys.exit(1 if fails else 0)
