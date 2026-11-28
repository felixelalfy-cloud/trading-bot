"""27 Nov 2026 - half-day close (13:00 NY): last entry and flatten move earlier by (16:00 - close).
Fake Alpaca, no network, no orders. Run: python tests/test_early_close.py   (exit 1 on any FAIL)"""
import os, sys, json, tempfile, types, datetime as _dt
os.environ["ALPACA_KEY"] = "test"; os.environ["ALPACA_SECRET"] = "test"; os.environ.pop("BOT_KILL", None)
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "tools"))
import claude_bot as cb
from alpaca.trading.enums import OrderSide, QueryOrderStatus
import pandas as pd

NY = cb.NY; dt = _dt.datetime; tm = _dt.time
O = lambda **k: types.SimpleNamespace(**k)
fails = 0
def check(name, cond, detail=""):
    global fails; fails += (not cond); print(f"{'PASS' if cond else 'FAIL'}  {name}  {detail}")

# ---- unit: session_times ----
half = O(is_open=True, next_close=dt(2026, 11, 27, 13, 0, tzinfo=NY))
norm = O(is_open=True, next_close=dt(2026, 11, 30, 16, 0, tzinfo=NY))
utc_half = O(is_open=True, next_close=dt(2026, 11, 27, 18, 0, tzinfo=_dt.timezone.utc))
le, fa, c = cb.session_times(half);  check("1 half day -> 12:15 / 12:35", (le, fa) == (tm(12, 15), tm(12, 35)), f"{le} {fa}")
le, fa, c = cb.session_times(norm);  check("2 normal day -> 15:15 / 15:35", (le, fa) == (tm(15, 15), tm(15, 35)))
le, fa, c = cb.session_times(utc_half); check("3 UTC timestamp converted (18:00 UTC = 13:00 NY)", (le, fa) == (tm(12, 15), tm(12, 35)))
le, fa, c = cb.session_times(O(is_open=False, next_close=dt(2026, 11, 27, 13, 0, tzinfo=NY)))
check("4 market closed -> defaults", (le, fa, c) == (tm(15, 15), tm(15, 35), None))
le, fa, c = cb.session_times(O(is_open=True)); check("5 clock without next_close -> defaults", (le, fa) == (tm(15, 15), tm(15, 35)))

# ---- integration: main() with a fake broker ----
CLK = {"now": None, "close": None}
class FakeDT(_dt.datetime):
    @classmethod
    def now(cls, tz=None):
        n = CLK["now"]; return cls(n.year, n.month, n.day, n.hour, n.minute, tzinfo=tz or NY)
class FakeTC:
    def __init__(self): self.submitted, self.closed, self.cancelled = [], [], []; self.positions, self.closed_orders = [], []
    def get_clock(self): return O(is_open=True, next_close=CLK["close"], timestamp=CLK["now"])
    def get_account(self): return O(equity="100000")
    def get_all_positions(self): return list(self.positions)
    def get_orders(self, req): return [] if req.status == QueryOrderStatus.OPEN else list(self.closed_orders)
    def get_asset(self, s): return O(tradable=True, shortable=True, easy_to_borrow=True)
    def submit_order(self, r): self.submitted.append(r)
    def cancel_order_by_id(self, i): self.cancelled.append(i)
    def close_position(self, s): self.closed.append(s); self.positions = [p for p in self.positions if p.symbol != s]
class FakeDC:
    def __init__(self, *a, **k): pass
    def get_stock_latest_trade(self, req):
        return {req.symbol_or_symbols: O(price=100.0, timestamp=CLK["now"].astimezone(_dt.timezone.utc) - _dt.timedelta(minutes=1))}
    def get_stock_bars(self, req):
        idx = pd.date_range(end=pd.Timestamp(CLK["now"].date(), tz=NY) - pd.Timedelta(days=1), periods=8, freq="D")
        return O(df=pd.DataFrame({"open": 100.0, "high": 101.0, "low": 99.0, "close": 100.0, "volume": 1e6}, index=idx))

def run(now, close, position=False):
    CLK["now"], CLK["close"] = now, close; day = now.date()
    idea = {"id": "nvda1", "symbol": "NVDA", "side": "buy", "entry_type": "market", "stop": 98.0, "target": 106.0,
            "risk_usd": 200, "valid_until": "15:00", "reason": "test"}
    root = tempfile.mkdtemp(); os.makedirs(os.path.join(root, "ideas"))
    json.dump({"written_at": f"{day}T10:00:00-05:00", "ideas": [idea], "cancel": []}, open(os.path.join(root, "ideas", "ideas.json"), "w"))
    cb.ROOT = root; cb.IDEAS = os.path.join(root, "ideas", "ideas.json"); cb.STATE_DIR = os.path.join(root, "state"); cb.LOG_DIR = os.path.join(root, "logs")
    cb.datetime = FakeDT; cb.time = types.SimpleNamespace(sleep=lambda s: CLK.update(now=CLK["now"] + _dt.timedelta(seconds=s))); cb.lines.clear(); cb.PLAN_ON = False; cb.MOVER_ON = False
    tc = FakeTC()
    if position:
        tc.positions = [O(symbol="AMD", qty="10", current_price="100", market_value="1000", avg_entry_price="101", unrealized_pl="-10")]
        tc.closed_orders = [O(client_order_id=f"claude-{day:%Y%m%d}-amd1-s98.00-t106.00", symbol="AMD", filled_qty="10", filled_avg_price="101",
                              side=OrderSide.BUY, legs=[], qty="10", limit_price=None, stop_price=None, status="filled", order_type=None, id="x1")]
    cb.TradingClient = lambda *a, **k: tc; cb.StockHistoricalDataClient = FakeDC
    cb.main()
    return tc, "\n".join(cb.lines)

H = dt(2026, 11, 27, 13, 0, tzinfo=NY); N = dt(2026, 11, 30, 16, 0, tzinfo=NY)
tc, lg = run(dt(2026, 11, 27, 12, 40, tzinfo=NY), H, position=True)
check("6 half day 12:40 with a position -> flattened", tc.closed == ["AMD"] and "EARLY CLOSE 13:00" in lg, lg[-400:] if tc.closed != ["AMD"] else "")
tc, lg = run(dt(2026, 11, 27, 12, 20, tzinfo=NY), H)
check("7 half day 12:20 new idea -> no entry", not tc.submitted and "After 12:15 NY: no new entries" in lg, lg[-300:] if tc.submitted else "")
tc, lg = run(dt(2026, 11, 27, 10, 5, tzinfo=NY), H)
check("8 half day 10:05 new idea -> trades normally", len(tc.submitted) == 1, lg[-300:] if not tc.submitted else "")
tc, lg = run(dt(2026, 11, 30, 12, 40, tzinfo=NY), N, position=True)
check("9 normal day 12:40 -> position kept, idea traded", tc.closed == [] and "NVDA" in [r.symbol for r in tc.submitted] and "EARLY CLOSE" not in lg, lg[-500:])
tc, lg = run(dt(2026, 11, 27, 12, 10, tzinfo=NY), H, position=True)
check("10 half day 12:10 with a position -> waits for 12:35 and flattens", tc.closed == ["AMD"] and "12:35 close-out" in lg, lg[-400:] if tc.closed != ["AMD"] else "")
tc, lg = run(dt(2026, 11, 27, 11, 40, tzinfo=NY), H, position=True)
check("11 half day 11:40 with a position -> waits 55 min for 12:35 and flattens", tc.closed == ["AMD"] and "12:35 close-out" in lg, lg[-400:] if tc.closed != ["AMD"] else "")
tc, lg = run(dt(2026, 11, 30, 14, 50, tzinfo=NY), N, position=True)
check("12 normal day 14:50 (45 min before 15:35) -> no long wait", "close-out -> waiting" not in lg and tc.closed == [], lg[-400:])
print("\nALL PASS" if not fails else f"\n{fails} FAILED"); sys.exit(1 if fails else 0)
