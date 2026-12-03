"""3 Dec 2026 - Tests the carried-in P&L fix of claude_bot.py (2 Dec false halt: AMD sold at the 15:35 close-out was
still listed in the last status of 1 Dec -> counted as carried in -> 'Claude P&L today -$6,539' -> FLATTEN at 09:56).
Uses the fake Alpaca of test_regime_paths.py (no network, no orders).
Run:  python tests/test_carry_in.py"""
import os, sys, json, tempfile, types, datetime as _dt
os.environ["ALPACA_KEY"] = "test"; os.environ["ALPACA_SECRET"] = "test"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd
import claude_bot as cb
from alpaca.trading.enums import OrderSide, QueryOrderStatus
from alpaca.data.timeframe import TimeFrameUnit

NY = cb.NY; DAY = _dt.date(2026, 11, 16); NOW = _dt.datetime(2026, 11, 16, 10, 35, tzinfo=NY)

class FakeDT(_dt.datetime):
    @classmethod
    def now(cls, tz=None): return cls(NOW.year, NOW.month, NOW.day, NOW.hour, NOW.minute, tzinfo=tz or NY)
O = lambda **k: types.SimpleNamespace(**k)

class FakeTC:
    def __init__(self, *a, **k): self.submitted, self.closed, self.cancelled = [], [], []; self.positions, self.closed_orders = [], []
    def get_clock(self): return O(is_open=True)
    def get_account(self): return O(equity="100000")
    def get_all_positions(self): return list(self.positions)
    def get_orders(self, req): return [] if req.status == QueryOrderStatus.OPEN else list(self.closed_orders)
    def get_asset(self, s): return O(tradable=True, shortable=True, easy_to_borrow=True)
    def submit_order(self, r): self.submitted.append(r)
    def cancel_order_by_id(self, i): self.cancelled.append(i)
    def close_position(self, s): self.closed.append(s); self.positions = [p for p in self.positions if p.symbol != s]

class FakeDC:
    def __init__(self, *a, **k): pass
    def get_stock_latest_trade(self, req): return {req.symbol_or_symbols: O(price=60.0)}
    def get_stock_bars(self, req):
        if req.timeframe.unit == TimeFrameUnit.Day:
            idx = pd.date_range(end=pd.Timestamp(DAY, tz=NY) - pd.Timedelta(days=1), periods=15, freq="D")
            return O(df=pd.DataFrame({"open": 500.0, "high": 507.5, "low": 492.5, "close": 500.0, "volume": 1e6}, index=idx))   # 3% daily range
        idx = pd.date_range(pd.Timestamp(_dt.datetime.combine(DAY, _dt.time(9, 30)), tz=NY), periods=12, freq="5min")
        c = [500 + 0.25 * (i + 1) for i in range(12)]                                                                       # +0.6% straight up
        return O(df=pd.DataFrame({"open": [x - 0.25 for x in c], "high": [x + 0.05 for x in c], "low": [x - 0.3 for x in c], "close": c, "volume": 1e5}, index=idx))


def run(prev_positions, held):
    root = tempfile.mkdtemp(); os.makedirs(os.path.join(root, "ideas")); os.makedirs(os.path.join(root, "state"))
    json.dump({"updated_ny": "2026-11-13 15:30", "claude_positions": prev_positions},
              open(os.path.join(root, "state", "claude_status.json"), "w"))
    cb.ROOT = root; cb.IDEAS = os.path.join(root, "ideas", "ideas.json"); cb.STATE_DIR = os.path.join(root, "state"); cb.LOG_DIR = os.path.join(root, "logs")
    cb.PLAN_LIVE = False
    cb.datetime = FakeDT; cb.time = types.SimpleNamespace(sleep=lambda s: None); cb.lines.clear()
    tc = FakeTC(); tc.positions = list(held)
    def close_fill(sym):   # like Alpaca: the market close fills at once and shows up as a filled SELL order of today
        for p in tc.positions:
            if p.symbol == sym:
                tc.closed_orders.append(O(client_order_id="close-" + sym, symbol=sym, filled_qty=p.qty, filled_avg_price=p.current_price,
                                          side=OrderSide.SELL, legs=[], qty=p.qty, status="filled", order_type=None, id="c-" + sym))
        tc.closed.append(sym); tc.positions = [p for p in tc.positions if p.symbol != sym]
    tc.close_position = close_fill
    cb.TradingClient = lambda *a, **k: tc; cb.StockHistoricalDataClient = FakeDC
    cb.main()
    sv = json.load(open(os.path.join(root, "state", "claude_daystart.json")))
    return tc, sv, "\n".join(cb.lines)

fails = 0
def check(name, cond, detail=""):
    global fails; fails += (not cond); print(f"{'PASS' if cond else 'FAIL'}  carry-in {name}  {detail}")

amd = [{"symbol": "AMD", "qty": 14, "price": 467.08}]
tc, sv, lg = run(amd, [])
check("1 sold-at-close position in last status -> not carried in, no halt",
      sv["start_value"] == 0 and "daily loss" not in lg and tc.closed == [], f"start {sv['start_value']}")
held = [O(symbol="AMD", qty="14", current_price="467.08", market_value="6539.12", avg_entry_price="461.55", unrealized_pl="77")]
tc, sv, lg = run(amd, held)
check("2 really held overnight -> counted, P&L ~0, no halt",
      abs(sv["start_value"] - 6539.12) < 0.01 and "daily loss" not in lg, f"start {sv['start_value']}")
tc, sv, lg = run([], [])
check("3 nothing yesterday -> 0", sv["start_value"] == 0)
print("\nALL PASS" if not fails else f"\n{fails} FAILED"); sys.exit(1 if fails else 0)
