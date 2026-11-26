"""26 Nov 2026 - READ-ONLY: swing bot fills + account equity per day -> logs/swing_fills.csv, logs/equity_daily.csv. No orders."""
import os, csv
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from alpaca.trading.client import TradingClient
from alpaca.trading.requests import GetOrdersRequest, GetPortfolioHistoryRequest
from alpaca.trading.enums import QueryOrderStatus
NY = ZoneInfo("America/New_York"); ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SW = {"SPY", "QQQ", "SSO", "QLD", "BIL", "SH", "PSQ"}
tc = TradingClient(os.environ["ALPACA_KEY"], os.environ["ALPACA_SECRET"], paper=True)
rows = []; d = datetime(2026, 10, 27, tzinfo=NY)
while d < datetime.now(NY):
    for o in tc.get_orders(GetOrdersRequest(status=QueryOrderStatus.CLOSED, after=d, until=d + timedelta(days=1), limit=500)):
        if o.symbol in SW and o.filled_qty and float(o.filled_qty) > 0:
            rows.append(dict(time=o.filled_at.astimezone(NY).strftime("%Y-%m-%d %H:%M"), symbol=o.symbol, side=o.side.value,
                             qty=float(o.filled_qty), price=float(o.filled_avg_price), cid=o.client_order_id))
    d += timedelta(days=1)
rows.sort(key=lambda r: r["time"])
with open(os.path.join(ROOT, "logs", "swing_fills.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["time", "symbol", "side", "qty", "price", "cid"]); w.writeheader(); w.writerows(rows)
h = tc.get_portfolio_history(GetPortfolioHistoryRequest(period="2M", timeframe="1D"))
with open(os.path.join(ROOT, "logs", "equity_daily.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["date", "equity", "pnl"])
    for t, e, p in zip(h.timestamp, h.equity, h.profit_loss):
        w.writerow([datetime.fromtimestamp(t, NY).strftime("%Y-%m-%d"), e, p])
print(len(rows), "swing fills")
