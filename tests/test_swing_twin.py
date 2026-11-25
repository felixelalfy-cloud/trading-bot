"""19 Nov 2026 - swing_v3: two runs at the same second must not trade twice (fixed client_order_id per day/symbol/step)."""
import os, sys
from datetime import date
os.environ.setdefault("ALPACA_KEY", "test"); os.environ.setdefault("ALPACA_SECRET", "test")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import swing_v3 as sw
from alpaca.trading.enums import OrderSide, TimeInForce


class FakeBroker:
    """Rejects a second order with the same client_order_id, like Alpaca (422)."""
    def __init__(self): self.ids = []
    def submit_order(self, req):
        if req.client_order_id in self.ids:
            raise Exception('{"code":40010001,"message":"client_order_id must be unique"}')
        self.ids.append(req.client_order_id); return req


fails = 0
def check(name, ok):
    global fails; fails += not ok; print(("PASS " if ok else "FAIL ") + name)

d = date(2026, 11, 18); b = FakeBroker()
o1 = sw.send(b, d, "SPY", 12, OrderSide.BUY, "buy", TimeInForce.DAY)
o2 = sw.send(b, d, "SPY", 12, OrderSide.BUY, "buy", TimeInForce.DAY)   # twin run, same second
check("first run's buy goes through", o1 is not None)
check("twin run's identical buy is refused -> None (no double size)", o2 is None and len(b.ids) == 1)
check("next day uses a new id", sw.send(b, date(2026, 11, 19), "SPY", 12, OrderSide.BUY, "buy", TimeInForce.DAY) is not None)
check("flip and buy of the same day have different ids", sw.order_id(d, "QQQ", "flip") != sw.order_id(d, "QQQ", "buy"))
real_18nov = '{"available":"0","code":40310000,"existing_qty":"12","held_for_orders":"12","message":"insufficient qty available for order (requested: 12, available: 0)","symbol":"QQQ"}'
check("18 Nov crash message counts as a twin", sw.is_twin_error(Exception(real_18nov)))
check("other errors are not hidden", not sw.is_twin_error(Exception("forbidden: account blocked")))
class Boom:
    def submit_order(self, req): raise Exception("500 server error")
try:
    sw.send(Boom(), d, "SPY", 1, OrderSide.BUY, "buy", TimeInForce.DAY); check("real errors still raise", False)
except Exception:
    check("real errors still raise", True)
check("id length <= 48 (Alpaca limit)", len(sw.order_id(d, "QQQ", "flip")) <= 48)

# 25 Nov 2026: a 3rd run with NEW ids (sell after an earlier flip) must also stop -> already_traded()
class O:
    def __init__(self, cid, filled): self.client_order_id = cid; self.filled_qty = filled
d24 = date(2026, 11, 24)
orders = [O("swing-20261124-QQQ-flip", "19"), O("swing-20261124-SPY-flip", "17"), O("abc-claude-1", "5")]
check("24 Nov: flip filled earlier -> already traded", sw.already_traded(orders, d24) == ["swing-20261124-QQQ-flip", "swing-20261124-SPY-flip"])
check("yesterday's swing orders do not block today", sw.already_traded(orders, date(2026, 11, 25)) == [])
check("unfilled (cancelled/expired) swing order does not block", sw.already_traded([O("swing-20261124-QQQ-buy", "0")], d24) == [])
check("Claude-bot orders are ignored", sw.already_traded([O("nvda1152-entry", "12")], d24) == [])
print("ALL PASS" if not fails else f"{fails} FAIL"); sys.exit(1 if fails else 0)
