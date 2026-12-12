"""12 Dec 2026: basket-MRD order ticket (no orders, pure logic)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import numpy as np, basket_ticket as bt
ok = True
def check(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
hist = np.linspace(500, 600, 250)
s, why = bt.decide(hist, 610, 590, 592)
check("price near the day's low -> IBS 0.1 -> signal", s and "IBS 0.10" in why)
s, _ = bt.decide(hist, 610, 590, 608)
check("price near the high, RSI2 high -> no signal", not s)
P = {"AAPL": 200.0, "MSFT": 400.0, "AMZN": 180.0, "GOOGL": 150.0}
t = bt.ticket(5000, P, True, False)
check("entry: 4 MOC buys, ~1,250 USD each", len(t) == 4 and t[0].startswith("BUY") and " 6 AAPL" in t[0] and "MSFT" in t[1])
check("exit: sell all", all(x.startswith("SELL") for x in bt.ticket(5000, P, False, True)))
check("hold / flat -> no order", "keep holding" in bt.ticket(5000, P, True, True)[0] and "stay flat" in bt.ticket(5000, P, False, False)[0])
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
