"""16 Nov 2026 - Tests the REGIME paths of claude_bot.py against a FAKE Alpaca (no network, no orders).
Simulated moment: a weekday, 10:35 New York, market open, QQQ up 0.6% since 9:30 above VWAP -> TREND-A says BUY.
Run:  python tests/test_regime_paths.py     (needs alpaca-py + pandas; prints PASS/FAIL per case, exit 1 on any FAIL)"""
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

def run(regime=None, raw=None, position=False):
    root = tempfile.mkdtemp(); os.makedirs(os.path.join(root, "ideas"))
    if regime is not None: json.dump(regime, open(os.path.join(root, "ideas", "regime.json"), "w"))
    if raw is not None: open(os.path.join(root, "ideas", "regime.json"), "w").write(raw)
    cb.ROOT = root; cb.IDEAS = os.path.join(root, "ideas", "ideas.json"); cb.STATE_DIR = os.path.join(root, "state"); cb.LOG_DIR = os.path.join(root, "logs")
    cb.PLAN_LIVE = PLAN_LIVE[0]
    cb.datetime = FakeDT; cb.time = types.SimpleNamespace(sleep=lambda s: None); cb.lines.clear()
    tc = FakeTC()
    if position:
        tc.positions = [O(symbol="NVDA", qty="10", current_price="100", market_value="1000", avg_entry_price="101", unrealized_pl="-10")]
        tc.closed_orders = [O(client_order_id=f"claude-{DAY:%Y%m%d}-nvda1-s98.00-t106.00", symbol="NVDA", filled_qty="10", filled_avg_price="101",
                              side=OrderSide.BUY, legs=[], qty="10", limit_price=None, stop_price=None, status="filled", order_type=None, id="x1")]
    cb.TradingClient = lambda *a, **k: tc; cb.StockHistoricalDataClient = FakeDC
    cb.main()
    st = json.load(open(os.path.join(root, "state", "claude_status.json")))
    return tc, st, "\n".join(cb.lines)

PLAN_LIVE = [True]   # these cases test the regime paths with TREND-A live (re-enable path)
R = lambda **k: dict(dict(date=str(DAY), mode="normal", size_mult=1.0, plan_ok=True, flatten=False, reason="test"), **k)
fails = 0
def check(name, cond, detail=""):
    global fails; fails += (not cond); print(f"{'PASS' if cond else 'FAIL'}  {name}  {detail}")

tc, st, lg = run(None);                      q1 = int(tc.submitted[0].qty) if tc.submitted else 0
check("1 no regime file -> normal, TREND-A buys TQQQ", len(tc.submitted) == 1 and tc.submitted[0].symbol == "TQQQ" and q1 > 0, f"qty {q1}")
tc, st, lg = run(R());                       check("2 normal file -> same size", len(tc.submitted) == 1 and int(tc.submitted[0].qty) == q1)
tc, st, lg = run(R(mode="event", size_mult=0.5)); q = int(tc.submitted[0].qty) if tc.submitted else 0
check("3 event x0.5 -> half size", len(tc.submitted) == 1 and abs(q - q1 / 2) <= 1, f"qty {q} vs {q1}")
tc, st, lg = run(R(mode="stress", size_mult=0.25, plan_ok=False))
check("4 plan off -> TREND-A vetoed, no order", not tc.submitted and any(r["status"] == "vetoed" for r in st["this_run"]) and "VETO" in lg)
tc, st, lg = run(R(mode="stress", size_mult=0.0)); check("5 size 0 -> rejected, no order", not tc.submitted and "size 0" in lg)
tc, st, lg = run(R(mode="stress", size_mult=0.25, plan_ok=False, flatten=True), position=True)
check("6 flatten -> position closed, no new order, flagged", tc.closed == ["NVDA"] and not tc.submitted and st["regime"]["halted_by_regime"])
tc, st, lg = run(R(date="2026-11-13", mode="stress", size_mult=0.0, plan_ok=False, flatten=True))
check("7 yesterday's file is ignored -> normal", len(tc.submitted) == 1 and int(tc.submitted[0].qty) == q1 and st["regime"]["mode"] == "normal")
tc, st, lg = run(raw="{not json");            check("8 broken file -> normal, still trades", len(tc.submitted) == 1 and int(tc.submitted[0].qty) == q1)
tc, st, lg = run(R(size_mult=5.0));           check("9 agent cannot raise size above 1", len(tc.submitted) == 1 and int(tc.submitted[0].qty) == q1 and st["regime"]["size_mult"] == 1.0)
tc, st, lg = run(R(mode="event", size_mult=0.5), position=True)
check("10 no flatten -> existing position untouched", tc.closed == [] )
PLAN_LIVE[0] = False
tc, st, lg = run(None)
check("11 PLAN_LIVE off (default since 26 Nov) -> TREND-A logged as shadow, no order", not tc.submitted and "SHADOW ONLY" in lg and any(r["status"] == "shadow" for r in st["this_run"]))
check("12 default in claude_bot.py is shadow-only", __import__("importlib").reload(cb).PLAN_LIVE is False)
print("\nALL PASS" if not fails else f"\n{fails} FAILED"); sys.exit(1 if fails else 0)
