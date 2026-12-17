"""26 Nov 2026 - kill switch + stale-price guard + audit, against a FAKE Alpaca (no network, no orders).
Run: python tests/test_kill_stale.py   (exit 1 on any FAIL)"""
import os, sys, json, tempfile, types, datetime as _dt
os.environ["ALPACA_KEY"] = "test"; os.environ["ALPACA_SECRET"] = "test"; os.environ.pop("BOT_KILL", None)
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "tests")); sys.path.insert(0, os.path.join(HERE, "tools"))
import claude_bot as cb
import audit as au
# 17 Dec 2026 (run M): no network in tests - the mover scan downloaded ~300 symbols from yfinance (2+ min, result always 0 for 2026-11-16)
cb.mover_scan.fetch_yf = lambda syms, today: ({}, {})
from alpaca.trading.enums import OrderSide, QueryOrderStatus
from alpaca.data.timeframe import TimeFrameUnit
import pandas as pd

NY = cb.NY; DAY = _dt.date(2026, 11, 16); NOW = _dt.datetime(2026, 11, 16, 11, 5, tzinfo=NY)
class FakeDT(_dt.datetime):
    @classmethod
    def now(cls, tz=None): return cls(NOW.year, NOW.month, NOW.day, NOW.hour, NOW.minute, tzinfo=tz or NY)
O = lambda **k: types.SimpleNamespace(**k)

class FakeTC:
    def __init__(self): self.submitted, self.closed, self.cancelled = [], [], []; self.positions, self.closed_orders = [], []
    def get_clock(self): return O(is_open=True)
    def get_account(self): return O(equity="100000")
    def get_all_positions(self): return list(self.positions)
    def get_orders(self, req): return [] if req.status == QueryOrderStatus.OPEN else list(self.closed_orders)
    def get_asset(self, s): return O(tradable=True, shortable=True, easy_to_borrow=True)
    def submit_order(self, r): self.submitted.append(r)
    def cancel_order_by_id(self, i): self.cancelled.append(i)
    def close_position(self, s): self.closed.append(s); self.positions = [p for p in self.positions if p.symbol != s]

AGE = {"min": 1}
class FakeDC:
    def __init__(self, *a, **k): pass
    def get_stock_latest_trade(self, req):
        ts = NOW.astimezone(_dt.timezone.utc) - _dt.timedelta(minutes=AGE["min"]) if AGE["min"] is not None else None
        return {req.symbol_or_symbols: O(price=100.0, timestamp=ts)}
    def get_stock_bars(self, req):
        idx = pd.date_range(end=pd.Timestamp(DAY, tz=NY) - pd.Timedelta(days=1), periods=8, freq="D")
        return O(df=pd.DataFrame({"open": 100.0, "high": 101.0, "low": 99.0, "close": 100.0, "volume": 1e6}, index=idx))

IDEA = {"id": "nvda1", "symbol": "NVDA", "side": "buy", "entry_type": "market", "stop": 98.0, "target": 106.0,
        "risk_usd": 200, "valid_until": "15:00", "reason": "test"}

def run(kill=None, env_kill=False, age=1, position=False):
    AGE["min"] = age
    root = tempfile.mkdtemp(); os.makedirs(os.path.join(root, "ideas"))
    json.dump({"written_at": f"{DAY}T10:00:00-05:00", "ideas": [IDEA], "cancel": []}, open(os.path.join(root, "ideas", "ideas.json"), "w"))
    if kill is not None: open(os.path.join(root, "KILL"), "w").write(kill)
    if env_kill: os.environ["BOT_KILL"] = "1"
    else: os.environ.pop("BOT_KILL", None)
    cb.ROOT = root; cb.IDEAS = os.path.join(root, "ideas", "ideas.json"); cb.STATE_DIR = os.path.join(root, "state"); cb.LOG_DIR = os.path.join(root, "logs")
    cb.datetime = FakeDT; cb.time = types.SimpleNamespace(sleep=lambda s: None); cb.lines.clear(); cb.PLAN_ON = False
    tc = FakeTC()
    if position:
        tc.positions = [O(symbol="AMD", qty="10", current_price="100", market_value="1000", avg_entry_price="101", unrealized_pl="-10")]
        tc.closed_orders = [O(client_order_id=f"claude-{DAY:%Y%m%d}-amd1-s98.00-t106.00", symbol="AMD", filled_qty="10", filled_avg_price="101",
                              side=OrderSide.BUY, legs=[], qty="10", limit_price=None, stop_price=None, status="filled", order_type=None, id="x1")]
    cb.TradingClient = lambda *a, **k: tc; cb.StockHistoricalDataClient = FakeDC
    cb.main()
    st = json.load(open(os.path.join(root, "state", "claude_status.json")))
    readme = open(os.path.join(root, "README.md")).read()
    return tc, st, "\n".join(cb.lines), readme

fails = 0
def check(name, cond, detail=""):
    global fails; fails += (not cond); print(f"{'PASS' if cond else 'FAIL'}  {name}  {detail}")

tc, st, lg, rd = run();                       check("1 no kill, fresh price -> trade placed", len(tc.submitted) == 1 and tc.submitted[0].symbol == "NVDA" and int(tc.submitted[0].qty) > 0 and st["kill_switch"] is False, lg[-300:] if not tc.submitted else "")
tc, st, lg, rd = run(kill="test");            check("2 KILL file -> no new trade, status+README show it", not tc.submitted and "KILL file" in str(st["kill_switch"]) and "ON" in rd)
tc, st, lg, rd = run(kill="", position=True); check("3 KILL file + open position -> position closed", tc.closed == ["AMD"] and not tc.submitted)
tc, st, lg, rd = run(env_kill=True);          check("4 BOT_KILL=1 variable -> no new trade", not tc.submitted and "BOT_KILL" in str(st["kill_switch"]))
os.environ.pop("BOT_KILL", None)
tc, st, lg, rd = run(age=25);                 check("5 last trade 25 min old -> rejected as stale", not tc.submitted and "stale price" in lg)
tc, st, lg, rd = run(age=9);                  check("6 last trade 9 min old -> still trades", len(tc.submitted) == 1)
tc, st, lg, rd = run(age=None);               check("7 no timestamp (unknown) -> not blocked", len(tc.submitted) == 1)
tc, st, lg, rd = run(position=True);          check("8 no kill -> existing position untouched", tc.closed == [])

# stale_minutes helper: naive timestamp treated as UTC
n = _dt.datetime(2026, 11, 16, 16, 0, tzinfo=_dt.timezone.utc)
check("9 stale_minutes naive=UTC", abs(cb.stale_minutes(_dt.datetime(2026, 11, 16, 15, 30), n) - 30) < 1e-6)

# audit: known numbers
a = au.audit({"d1": 100, "d2": -50, "d3": 0, "d4": 200, "d5": -100}, capital=10000)
check("10 audit totals", a["total"] == 150 and a["traded_days"] == 4 and a["win_rate"] == 0.5 and a["profit_factor"] == 2.0, str(a))
check("11 audit drawdown", a["max_drawdown"] == -100, str(a["max_drawdown"]))
check("12 audit luck flag (profit only from best day)", a["total_without_best_day"] == -50 and any("LUCK" in v for v in a["verdict"]))
m = au.audit({"a": -100, "b": -400, "c": 50, "d": 60, "e": -100, "f": -500, "g": 40, "h": 50}, capital=10000)
check("13 audit martingale flag (bigger after losses)", any("MARTINGALE" in v for v in m["verdict"]), str(m.get("size_after_loss_vs_after_win")))
check("14 audit empty", au.audit({"x": 0})["verdict"][0].startswith("No trading"))
import datetime as D
T = D.date(2026, 11, 26)
check("15 auto-kill: -2,100 in last 10 days -> on", cb.auto_kill_reason({"2026-11-20": -1200, "2026-11-24": -900}, T).startswith("AUTO"))
check("16 auto-kill: -1,900 -> off", cb.auto_kill_reason({"2026-11-20": -1000, "2026-11-24": -900}, T) == "")
old = {f"2026-10-{d:02d}": 0.0 for d in range(10, 20)}; old["2026-10-01"] = -5000
check("17 auto-kill: big loss older than 10 days -> off (self-resets)", cb.auto_kill_reason(old, T) == "")
check("18 auto-kill: today's own P&L not counted", cb.auto_kill_reason({"2026-11-26": -5000}, T) == "")
real = __import__("json").load(open(os.path.join(HERE, "state", "claude_daily.json")))
check("19 auto-kill would never have fired on the real history", all(cb.auto_kill_reason(real, D.date.fromisoformat(k)) == "" for k in real))
print("\nALL PASS" if not fails else f"\n{fails} FAILED"); sys.exit(1 if fails else 0)
