"""13 Dec 2026 (run G): a sleeve with "off": true in the config makes no new entries (decision rules may switch off PEAD /
peadw); exits of positions it already holds are untouched (they do not go through enter())."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
os.environ.setdefault("ALPACA_KEY", "x"); os.environ.setdefault("ALPACA_SECRET", "y"); os.environ["BF_DRY"] = "true"
import bf_live
ok = True
def check(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
e = bf_live.Engine.__new__(bf_live.Engine)
e.done = set(); e.open = {}; e.cfg = {"max_open": 11}; e.ledger = {}
calls = []
def price(sym): calls.append(sym); return None     # stops enter() right after the off-check when the sleeve is on
e.price = price
e.enter({"id": "peadw", "off": True, "frac": 0.1}, "AAA", 1, daily=True)
check("off sleeve: enter() stops before any price/order work", calls == [] and "AAA" not in e.open)
st2 = dict({"id": "peadw", "off": True}); st2["frac"] = 0.05     # the sleeves copy st -> flag survives
e.enter(st2, "BBB", 1, daily=True)
check("flag survives the dict(st) copy the sleeves make", calls == [])
e.enter({"id": "pead", "frac": 0.1}, "CCC", 1, daily=True)
check("sleeve without the flag goes on as before", calls == ["CCC"])
cfg = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "research/brute/live_tomorrow.json")))
check("live config: no sleeve is off today", not any(s.get("off") for s in cfg["strategies"]))
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
