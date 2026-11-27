"""27 Nov 2026 - MOVER rule + sizing changes, against a FAKE Alpaca and fake market data (no network, no orders).
Run: python tests/test_mover.py   (exit 1 on any FAIL)"""
import os, sys, json, tempfile, types, datetime as _dt
os.environ["ALPACA_KEY"] = "test"; os.environ["ALPACA_SECRET"] = "test"; os.environ.pop("BOT_KILL", None)
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "tools"))
import pandas as pd, numpy as np
import claude_bot as cb, mover_scan as ms
from alpaca.trading.enums import QueryOrderStatus

fails = 0
def check(n, c, d=""):
    global fails; fails += (not c); print(f"{'PASS' if c else 'FAIL'}  {n}  {d}")

NY = cb.NY; DAY = _dt.date(2026, 11, 16)
def bars(start, step, n=6, vol=2e6, wick=0.2):
    idx = pd.date_range(pd.Timestamp(_dt.datetime.combine(DAY, _dt.time(9, 30)), tz=NY), periods=n, freq="5min")
    c = [start + step * (i + 1) for i in range(n)]
    return pd.DataFrame({"open": [x - step for x in c], "high": [max(x, x - step) + wick for x in c],
                         "low": [min(x, x - step) - wick for x in c], "close": c, "volume": vol}, index=idx)
D = lambda pc=100.0, atr=3.0, av=1e7: dict(prev_close=pc, atr=atr, avg_vol=av)

# ---- unit: candidates() ----
up = bars(105, 0.5)                    # +8% and rising -> above VWAP
c = ms.candidates({"UPX": up}, {"UPX": D()}, "10:00")
check("1 up-mover above VWAP, rvol high -> BUY", len(c) == 1 and c[0]["side"] == "buy" and c[0]["stop"] < c[0]["px"] < c[0]["target"], str(c))
if c: check("2 stop = VWAP - 0.2 ATR, target = 2R", abs(c[0]["stop"] - (c[0]["vwap"] - 0.6)) < 0.011 and abs((c[0]["target"] - c[0]["px"]) - 2 * (c[0]["px"] - c[0]["stop"])) < 0.02)
dn = bars(95, -0.5)
c = ms.candidates({"DNX": dn}, {"DNX": D()}, "10:00")
check("3 down-mover below VWAP -> SELL", len(c) == 1 and c[0]["side"] == "sell" and c[0]["stop"] > c[0]["px"], str(c))
fade = bars(110, -0.8)                  # +~5% but falling: price below VWAP
check("4 up-mover BELOW its VWAP -> no trade", ms.candidates({"F": fade}, {"F": D()}, "10:00") == [])
check("5 move under 4% -> no trade", ms.candidates({"S": bars(101, 0.3)}, {"S": D()}, "10:00") == [])
check("6 low volume (rvol < 2) -> no trade", ms.candidates({"L": bars(105, 0.5, vol=1e3)}, {"L": D()}, "10:00") == [])
check("7 only bars that started before the slot count", ms.candidates({"UPX": up}, {"UPX": D()}, "09:40") == [])  # 2 bars < 3
check("8 penny stock (< $5) skipped", ms.candidates({"P": bars(4.2, 0.05)}, {"P": D(pc=3.9, atr=0.3)}, "10:00") == [])
two = ms.candidates({"A": bars(105, 0.5), "B": bars(108, 0.5)}, {"A": D(), "B": D()}, "10:00")
check("9 ranked by rvol x move (bigger mover first)", [x["symbol"] for x in two] == ["B", "A"], str([x["symbol"] for x in two]))
# ---- unit: slots ----
check("10 slot 9:55 due at 10:10", ms.due_slot("10:10", []) == "09:55")
check("11 slot not due twice", ms.due_slot("10:10", ["09:55"]) is None)
check("12 slot window closes after 30 min", ms.due_slot("10:26", []) is None)
check("13 12:55 slot at 13:20", ms.due_slot("13:20", ["09:55", "10:55", "11:55"]) == "12:55")
check("14 nothing before 9:55", ms.due_slot("09:50", []) is None)

# ---- integration: full bot run with fake broker + fake scan ----
NOW = [_dt.datetime(2026, 11, 16, 10, 5, tzinfo=NY)]
class FakeDT(_dt.datetime):
    @classmethod
    def now(cls, tz=None): n = NOW[0]; return cls(n.year, n.month, n.day, n.hour, n.minute, tzinfo=tz or NY)
O = lambda **k: types.SimpleNamespace(**k)
class FakeTC:
    def __init__(self): self.submitted = []; self.positions = []; self.closed = []
    def get_clock(self): return O(is_open=True)
    def get_account(self): return O(equity="100000")
    def get_all_positions(self): return list(self.positions)
    def get_orders(self, req): return []
    def get_asset(self, s): return O(tradable=True, shortable=True, easy_to_borrow=True)
    def submit_order(self, r): self.submitted.append(r)
    def cancel_order_by_id(self, i): pass
    def close_position(self, s): self.closed.append(s)
PX = {"UPX": float(up.close.iloc[-1]), "DNX": float(dn.close.iloc[-1]), "NVDA": 100.0}
class FakeDC:
    def __init__(self, *a, **k): pass
    def get_stock_latest_trade(self, req):
        s = req.symbol_or_symbols
        return {s: O(price=PX.get(s, 100.0), timestamp=NOW[0].astimezone(_dt.timezone.utc) - _dt.timedelta(minutes=1))}
    def get_stock_bars(self, req):
        idx = pd.date_range(end=pd.Timestamp(DAY, tz=NY) - pd.Timedelta(days=1), periods=8, freq="D")
        return O(df=pd.DataFrame({"open": 100.0, "high": 101.0, "low": 99.0, "close": 100.0, "volume": 1e6}, index=idx))
SCAN = {"calls": 0, "fail": False}
def fake_fetch(syms, today):
    SCAN["calls"] += 1
    if SCAN["fail"]: raise RuntimeError("yahoo down")
    return {"UPX": up, "DNX": dn}, {"UPX": D(), "DNX": D()}
ms.fetch_yf = fake_fetch; ms.headlines = lambda *a, **k: {"UPX": "UPX wins big contract"}
ms.universe = lambda: ["UPX", "DNX"]
cb.MOVER_LIVE = True   # integration cases below test the live path (re-enable path)

def run(root=None, now=None, X=None, kill=False, ideas=None):
    if now: NOW[0] = now
    root = root or tempfile.mkdtemp(); os.makedirs(os.path.join(root, "ideas"), exist_ok=True)
    if X is not None:
        json.dump({"date": str(DAY), "X": X}, open(os.path.join(root, "ideas", "risk_x.json"), "w"))
    if ideas is not None:
        json.dump({"written_at": f"{DAY}T09:50:00-05:00", "ideas": ideas, "cancel": []}, open(os.path.join(root, "ideas", "ideas.json"), "w"))
    if kill: open(os.path.join(root, "KILL"), "w").write("t")
    cb.ROOT = root; cb.IDEAS = os.path.join(root, "ideas", "ideas.json"); cb.STATE_DIR = os.path.join(root, "state"); cb.LOG_DIR = os.path.join(root, "logs")
    cb.datetime = FakeDT; cb.time = types.SimpleNamespace(sleep=lambda s: None); cb.lines.clear(); cb.PLAN_ON = False
    tc = FakeTC(); cb.TradingClient = lambda *a, **k: tc; cb.StockHistoricalDataClient = FakeDC
    cb.main()
    return tc, "\n".join(cb.lines), root

risk = lambda o: abs(float(o.qty) * (PX[o.symbol] - float(o.stop_loss.stop_price)))
tc, lg, root = run(X=0.25)
syms = sorted(o.symbol for o in tc.submitted)
check("15 10:05 run: both movers placed as brackets", syms == ["DNX", "UPX"] and all(o.take_profit and o.stop_loss for o in tc.submitted), lg[-600:] if syms != ["DNX", "UPX"] else "")
if tc.submitted:
    rs = [risk(o) for o in tc.submitted]
    check("16 MOVER risk ~0.4% of equity ($400), NOT cut by X=0.25", all(300 <= r <= 410 for r in rs), str([round(r) for r in rs]))
    check("17 headline attached in the log", "UPX wins big contract" in lg)
    check("18 one trade <= 25% of equity", all(float(o.qty) * PX[o.symbol] <= 25000.01 for o in tc.submitted))
tc2, lg2, _ = run(root=root, now=_dt.datetime(2026, 11, 16, 10, 20, tzinfo=NY))
check("19 same slot later -> no second scan, no duplicate trades", not any(o.symbol in ("UPX", "DNX") for o in tc2.submitted) and SCAN["calls"] == 1, f"calls {SCAN['calls']}")
tc3, lg3, _ = run(now=_dt.datetime(2026, 11, 16, 10, 5, tzinfo=NY), kill=True)
check("20 KILL -> no mover trades", not tc3.submitted)
SCAN["fail"] = True
tc4, lg4, _ = run(now=_dt.datetime(2026, 11, 16, 10, 5, tzinfo=NY))
check("21 scan failure -> logged, no crash, no trades", not tc4.submitted and "scan failed" in lg4)
SCAN["fail"] = False
tc5, lg5, _ = run(now=_dt.datetime(2026, 11, 16, 9, 50, tzinfo=NY))
check("22 before 9:55 -> no scan", not tc5.submitted and "[mover]" not in lg5)
# Claude idea: X floor 0.75 (was cut to 0.25)
idea = [{"id": "nvda1", "symbol": "NVDA", "side": "buy", "entry_type": "market", "stop": 98.0, "target": 106.0, "risk_usd": 400, "reason": "[news] test"}]
tc6, lg6, _ = run(now=_dt.datetime(2026, 11, 16, 9, 50, tzinfo=NY), X=0.25, ideas=idea)
nv = [o for o in tc6.submitted if o.symbol == "NVDA"]
check("23 Claude idea with X=0.25 -> sized at X floor 0.75 ($300 risk)", len(nv) == 1 and abs(risk(nv[0]) - 300) < 2.01, f"{risk(nv[0]) if nv else None}")
check("24 daily loss stop is -1500", cb.DAILY_LOSS_STOP == -1500)
cb.MOVER_LIVE = False
tc7, lg7, _ = run(now=_dt.datetime(2026, 11, 16, 10, 5, tzinfo=NY))
check("25 default SHADOW: scan runs and logs, NO orders", not tc7.submitted and "SHADOW ONLY" in lg7)
check("26 default in claude_bot.py is MOVER_LIVE False", __import__("importlib").reload(cb).MOVER_LIVE is False)
print("\nALL PASS" if not fails else f"\n{fails} FAILED"); sys.exit(1 if fails else 0)
