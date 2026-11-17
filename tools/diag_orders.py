# Prints today's QQQ/BIL/SSO/QLD orders and the account's buying power (paper). Read-only.
import os
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from alpaca.trading.client import TradingClient
from alpaca.trading.requests import GetOrdersRequest
from alpaca.trading.enums import QueryOrderStatus
tc = TradingClient(os.environ["ALPACA_KEY"], os.environ["ALPACA_SECRET"], paper=True)
a = tc.get_account()
print("equity", a.equity, "cash", a.cash, "buying_power", a.buying_power, "regt_bp", a.regt_buying_power,
      "daytrading_bp", a.daytrading_buying_power, "multiplier", a.multiplier, "pdt", a.pattern_day_trader)
since = datetime.now(ZoneInfo("America/New_York")) - timedelta(days=2)
for o in tc.get_orders(GetOrdersRequest(status=QueryOrderStatus.ALL, after=since, limit=100)):
    if o.symbol in ("QQQ", "BIL", "SSO", "QLD", "SPY"):
        print(o.submitted_at, o.symbol, o.side, o.type, o.time_in_force, "qty", o.qty, "filled", o.filled_qty,
              "avg", o.filled_avg_price, "status", o.status, "canceled_at", o.canceled_at, "failed_at", o.failed_at)
for p in tc.get_all_positions():
    print("POS", p.symbol, p.qty, p.market_value)
# 10 Nov 2026: also list ALL still-open orders, whatever their age (an old GTC stop blocked the swing bot on 9 Nov)
for o in tc.get_orders(GetOrdersRequest(status=QueryOrderStatus.OPEN, limit=100)):
    print("OPEN", o.submitted_at, o.symbol, o.side, o.type, o.time_in_force, "qty", o.qty, "stop", o.stop_price, "limit", o.limit_price)
# 17 Nov 2026: open orders WITH nested legs (to check the stop leg the winner management moves)
for o in tc.get_orders(GetOrdersRequest(status=QueryOrderStatus.OPEN, limit=100, nested=True)):
    print("NESTED", o.symbol, o.side, o.order_type, o.status, "stop", o.stop_price, "limit", o.limit_price, "cid", o.client_order_id)
    for l in (o.legs or []):
        print("   LEG", l.symbol, l.side, l.order_type, l.status, "stop", l.stop_price, "limit", l.limit_price, "id", l.id)
since_day = datetime.now(ZoneInfo("America/New_York")).replace(hour=0, minute=0)
for o in tc.get_orders(GetOrdersRequest(status=QueryOrderStatus.ALL, after=since_day, limit=200, nested=True)):
    for l in (o.legs or []):
        if str(getattr(l.status, "value", l.status)) in ("new", "held", "accepted", "replaced", "pending_replace"):
            print("TODAYLEG", o.symbol, "parent", o.client_order_id, "->", l.order_type, l.status, "stop", l.stop_price, "limit", l.limit_price)
