"""7 Dec 2026 - BRUTE-FORCE LIVE ENGINE (PAPER ONLY).
One long process per session: polls 5-min bars, runs many strategy variants side by side, each on its own symbols,
logs every order with the strategy id in client_order_id, and writes a per-strategy P&L table at the end.
Config: BF_CONFIG=research/brute/live_<name>.json  (see live_today.json)
Today (7 Dec): "anything goes" day on the old paper account -> execution test + live data for every family.
From 8 Dec: the same engine runs only the strategies that survived the brute-force backtest, sized off a
VIRTUAL 50,000 account (state/bf_ledger.json), so no account reset is needed.
"""
import os, sys, json, time, math, subprocess, traceback
from datetime import datetime, timedelta, time as dtime
from zoneinfo import ZoneInfo
import pandas as pd, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

NY = ZoneInfo("America/New_York")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY = os.environ.get("ALPACA_KEY", "").strip(); SECRET = os.environ.get("ALPACA_SECRET", "").strip()
CFG_PATH = os.environ.get("BF_CONFIG", os.path.join(ROOT, "research/brute/live_today.json"))
MAX_MIN = float(os.environ.get("BF_MAX_MIN", "345"))       # GitHub job limit 360 min -> hand over before
DRY = os.environ.get("BF_DRY", "false").lower() == "true"
LEDGER = os.path.join(ROOT, "state/bf_ledger.json")
T0 = time.time()
# 17 Dec 2026 (run K): a test run by hand as 'python tests/test_x.py' (no BF_NOLOG) wrote fake trades into logs/bf_live/<today>.log
# and the nightly scorecard then counted fake gross-cap trims. The live engine runs as tools/bf_live.py, never from tests/.
_UNDER_TESTS = os.path.basename(os.path.dirname(os.path.abspath(sys.argv[0] if sys.argv and sys.argv[0] else "."))) == "tests"


def log(*a):
    s = f"{datetime.now(NY):%H:%M:%S} " + " ".join(str(x) for x in a)
    print(s, flush=True)
    if os.environ.get("BF_NOLOG") == "1": return      # 13 Dec 2026: tests (tests.yml, tools/run_tests.sh) must not write log files
    if _UNDER_TESTS: return                            # 17 Dec 2026: also when a test file is run directly without BF_NOLOG
    try:
        d = os.path.join(ROOT, "logs/bf_live"); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, f"{datetime.now(NY):%Y-%m-%d}.log"), "a").write(s + "\n")
    except Exception:
        pass


def acct_hash(raw):
    import hashlib
    return "h" + hashlib.sha256(raw.encode()).hexdigest()[:12]


def hm(s):
    h, m = s.split(":"); return int(h) * 60 + int(m)


def close_shift(clock):
    """10 Dec 2026 (night worker): minutes the session closes early today (180 on a 13:00 half day such as 24 Dec), else 0.
    Uses Alpaca clock.next_close while the market is open (same idea as claude_bot.session_times)."""
    try:
        if not getattr(clock, "is_open", False) or getattr(clock, "next_close", None) is None: return 0
        c = clock.next_close
        if getattr(c, "tzinfo", None) is not None: c = c.astimezone(NY)
        return max(0, min(390, 16 * 60 - (c.hour * 60 + c.minute)))
    except Exception:
        return 0


def hm_close(s, shift):
    """Close-anchored times (15:00 or later: MRD 15:50, last entry, flatten, 16:02 end) move earlier by the early-close shift."""
    t = hm(s); return t - shift if shift and t >= 15 * 60 else t


class Engine:
    def __init__(self, cfg):
        from alpaca.trading.client import TradingClient
        from alpaca.data.historical import StockHistoricalDataClient
        self.cfg = cfg
        self.tc = TradingClient(KEY, SECRET, paper=True)          # PAPER ONLY
        self.dc = StockHistoricalDataClient(KEY, SECRET)
        self.today = datetime.now(NY).date()
        self.tag = f"bf{self.today:%m%d}"
        self.syms = sorted({s for st in cfg["strategies"] for s in st["symbols"]})
        self.done = set()          # (sid, sym) entries already made today
        self.open = {}             # sym -> dict(sid, side, qty, exit_tm, entry_t, daily)
        self.bars = {}; self.last_fetch_slot = None
        self.prev_close = {}; self.daily_close = {}
        self.n_orders = 0
        self.shift = 0             # early-close minutes (set in run() from the Alpaca clock)
        self.ledger = self.load_ledger()

    def hm(self, s):
        return hm_close(s, getattr(self, "shift", 0))

    # ------------------------------------------------------------ ledger (virtual account)
    def load_ledger(self):
        try: return json.load(open(LEDGER))
        except Exception: return {"start_equity": self.cfg.get("virtual_equity"), "realized": 0.0, "days": {}, "open_daily": {}}

    def equity(self):
        """Virtual account: start 50,000 + (real paper equity now - real equity when the virtual account started).
        Works because nothing else trades this paper account (other bots disabled 7 Dec)."""
        acct = self.tc.get_account(); eq = float(acct.equity)
        if self.cfg.get("virtual_equity"):
            # 11 Dec 2026: new Alpaca paper account (new keys) -> start the virtual account fresh automatically
            raw = str(getattr(acct, "account_number", "") or getattr(acct, "id", ""))
            # 12 Dec 2026: public repo -> keep only a short hash of the account id in the ledger (migrate a raw value once)
            aid = acct_hash(raw) if raw else ""
            if raw and self.ledger.get("account") == raw: self.ledger["account"] = aid
            if aid and self.ledger.get("account") and self.ledger["account"] != aid:
                log(f"NEW paper account {aid} (was {self.ledger['account']}) -> fresh ledger")
                self.ledger = {"start_equity": float(self.cfg["virtual_equity"]), "realized": 0.0, "days": {}, "open_daily": {}}
            if aid: self.ledger["account"] = aid
            if not self.ledger.get("baseline_equity"):
                self.ledger["baseline_equity"] = eq; self.ledger["start_equity"] = float(self.cfg["virtual_equity"])
                self.ledger["start_date"] = str(self.today); log(f"virtual account starts: 50,000 = real {eq:,.2f}")
            return float(self.ledger["start_equity"]) + eq - float(self.ledger["baseline_equity"])
        return eq

    # ------------------------------------------------------------ data
    def fetch_daily(self):
        from alpaca.data.requests import StockBarsRequest
        from alpaca.data.timeframe import TimeFrame
        from alpaca.data.enums import DataFeed
        start = datetime.combine(self.today - timedelta(days=430), dtime(0, 0), NY)
        end = datetime.combine(self.today, dtime(0, 0), NY)
        for feed in (DataFeed.SIP, DataFeed.IEX):
            try:
                df = self.dc.get_stock_bars(StockBarsRequest(symbol_or_symbols=self.syms, timeframe=TimeFrame.Day, start=start, end=end, feed=feed)).df
                for s in df.index.get_level_values(0).unique():
                    x = df.xs(s, level=0)
                    x = x[x.index.tz_convert(NY).date < self.today]
                    if len(x):
                        self.prev_close[s] = float(x.close.iloc[-1]); self.daily_close[s] = x.close.astype(float).values
                        self.daily_open = getattr(self, "daily_open", {}); self.daily_open[s] = x.open.astype(float).values
                        self.daily_last = getattr(self, "daily_last", {}); self.daily_last[s] = x.index[-1].tz_convert(NY).date()
                log("prev closes", len(self.prev_close), "via", feed); return
            except Exception as e:
                log("daily fetch failed", feed, e)

    def bar_syms(self):
        """12 Dec 2026 pm: 5-min bars only where a strategy can use them today: every non-PEAD symbol, PEAD symbols with a
        fresh earnings release, and anything held (price fallback). PEAD has 300+ names; fetching all of them every 5 min is waste."""
        kinds = {}
        for st in self.cfg["strategies"]:
            for x in st["symbols"]: kinds.setdefault(x, set()).add(st["kind"])
        rel = getattr(self, "releases", {}) or {}
        keep = [x for x in self.syms if kinds.get(x, {"?"}) != {"pead"} or x in rel or x in self.open]
        return keep or self.syms

    def fetch_bars(self):
        from alpaca.data.requests import StockBarsRequest
        from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
        from alpaca.data.enums import DataFeed
        now = datetime.now(NY)
        start = datetime.combine(self.today, dtime(9, 30), NY)
        try:
            df = self.dc.get_stock_bars(StockBarsRequest(symbol_or_symbols=self.bar_syms(), timeframe=TimeFrame(5, TimeFrameUnit.Minute),
                                                         start=start, end=now, feed=DataFeed.IEX)).df
        except Exception as e:
            log("bar fetch failed", e); return False
        out = {}
        for s in df.index.get_level_values(0).unique():
            x = df.xs(s, level=0)[["open", "high", "low", "close", "volume"]].copy()
            x.index = x.index.tz_convert(NY)
            x = x[(x.index + pd.Timedelta(minutes=5)) <= now]            # completed bars only
            x = x[x.index.time < dtime(16, 0)]
            x["tm"] = x.index.hour * 60 + x.index.minute
            out[s] = x
        self.bars = out
        return True

    def price(self, s):
        from alpaca.data.requests import StockLatestTradeRequest
        from alpaca.data.enums import DataFeed
        try:
            return float(self.dc.get_stock_latest_trade(StockLatestTradeRequest(symbol_or_symbols=s, feed=DataFeed.IEX))[s].price)
        except Exception:
            b = self.bars.get(s); return float(b.close.iloc[-1]) if b is not None and len(b) else None

    # ------------------------------------------------------------ orders
    def cid(self, sid, sym, kind):
        self.n_orders += 1
        return f"{self.tag}-{sid}-{sym}-{kind}{self.n_orders}"[:48]

    def moc_ok(self, st):
        """13 Dec 2026 (research/mission/m7_cfd_engine_check.md, m1_exec_1550.md): optional market-on-close orders (p.moc true).
        The backtests trade AT the close; a 15:50 market order paid ~5-13 bp on signal days. Alpaca accepts 'cls' orders only
        until ~15:50 NY, so MOC is used only when the clock is before 15:49 (shifted on half days); else a normal DAY order.
        Default off: nothing changes for sleeves without p.moc."""
        if not st.get("p", {}).get("moc"): return False
        try: nowm = self.now_min()
        except Exception: return False
        return nowm <= self.hm("15:49")

    def now_min(self):
        from datetime import datetime as _dt
        from zoneinfo import ZoneInfo as _Z
        t = _dt.now(_Z("America/New_York")); return t.hour * 60 + t.minute

    def enter(self, st, sym, side, stop=None, target=None, exit_tm=None, daily=False, why=""):
        from alpaca.trading.requests import MarketOrderRequest, StopLossRequest, TakeProfitRequest
        from alpaca.trading.enums import OrderSide, TimeInForce, OrderClass
        key = (st["id"], sym)
        if key in self.done or sym in self.open: return
        if st.get("off"):          # 13 Dec 2026 (run G): sleeve wound down by config; its exits still run as normal
            log(f"sleeve {st['id']} is OFF in the config -> no new entry {sym}"); return
        if len(self.open) >= self.cfg.get("max_open", 40): log("max_open reached, skip", st["id"], sym); return
        px = self.price(sym)
        if not px: return
        notional = self.equity() * float(st.get("frac", self.cfg.get("frac", 0.1)))
        notional = self.fit_gross(notional, st["id"], sym)
        qty = int(notional // px)
        if qty < 1: return
        if stop is not None and (side == 1 and stop >= px or side == -1 and stop <= px): log("stop on wrong side, skip", st["id"], sym); return
        if target is not None and (side == 1 and target <= px or side == -1 and target >= px): target = None
        self.done.add(key)
        moc = stop is None and target is None and self.moc_ok(st)
        req = dict(symbol=sym, qty=qty, side=OrderSide.BUY if side == 1 else OrderSide.SELL,
                   time_in_force=TimeInForce.CLS if moc else TimeInForce.DAY, client_order_id=self.cid(st["id"], sym, "e"))
        if stop is not None or target is not None:
            if stop is None: stop = px * (1 - side * 0.05)                      # far safety stop if only a target
            if target is None: target = px * (1 + side * 0.25)                  # far dummy target (bracket needs both)
            req.update(order_class=OrderClass.BRACKET, stop_loss=StopLossRequest(stop_price=round(stop, 2)),
                       take_profit=TakeProfitRequest(limit_price=round(target, 2)))
        log(f"ENTER {st['id']} {sym} {'LONG' if side == 1 else 'SHORT'} {qty} @~{px:.2f} stop={stop and round(stop, 2)} tgt={target and round(target, 2)} exit={exit_tm} {why}")
        if moc: log(f"  {sym}: market-on-close order (cls)")
        if DRY: self.open[sym] = dict(sid=st["id"], side=side, qty=qty, exit_tm=exit_tm, daily=daily, tif="cls" if moc else "day"); return
        try:
            self.tc.submit_order(MarketOrderRequest(**req))
            self.open[sym] = dict(sid=st["id"], side=side, qty=qty, exit_tm=exit_tm, daily=daily, t=time.time())
            self.pending_gross = getattr(self, "pending_gross", {}); self.pending_gross[sym] = qty * px
            getattr(self, "closed_syms", set()).discard(sym)
            if moc: self.open[sym]["tif"] = "cls"          # fills only at 16:00 -> sync_closed must not drop it
        except Exception as e:
            log("order failed", st["id"], sym, e)

    def fit_gross(self, notional, sid, sym):
        """12 Dec 2026: MRD 1.0 + TOM 0.33 + PEAD 0.5 + ROT 0.5 can reach 2.33x equity, above Alpaca's 2x overnight
        buying power -> orders would be rejected. Shrink a new entry so total gross stays <= max_gross x real equity."""
        cap = float(self.cfg.get("max_gross", 1.9))
        try:
            acct = self.tc.get_account(); eq = float(acct.equity)
            # 13 Dec 2026 (research/mission/m4_gross_cap.md): positions endpoint can lag our own orders by a moment.
            # Exits sent this run (incl. queued MOC exits) no longer use room; entries sent this run that do not show
            # as a position yet still do. Before: a month-end ROT switch or an MRD exit could shrink the next entry.
            closed = getattr(self, "closed_syms", set()); pend = getattr(self, "pending_gross", {})
            gross = 0.0; seen = set()
            for p in self.tc.get_all_positions():
                psym = getattr(p, "symbol", None); seen.add(psym)
                if psym is not None and psym in closed: continue
                gross += abs(float(p.market_value))
            gross += sum(v for k, v in pend.items() if k not in seen)
        except Exception:
            return notional
        room = cap * eq - gross
        if room < notional:
            log(f"gross cap {cap}x: {sid} {sym} notional {notional:,.0f} -> {max(0, room):,.0f} (gross now {gross:,.0f}, equity {eq:,.0f})")
            return max(0.0, room)
        return notional

    def close(self, sym, why, moc=False):
        from alpaca.trading.requests import MarketOrderRequest, GetOrdersRequest
        from alpaca.trading.enums import OrderSide, TimeInForce, QueryOrderStatus
        o = self.open.pop(sym, None)
        if DRY: log("CLOSE(dry)", sym, why, "(cls)" if moc else ""); self.last_close_tif = "cls" if moc else "day"; return
        try:
            for od in self.tc.get_orders(GetOrdersRequest(status=QueryOrderStatus.OPEN, symbols=[sym], nested=True)):
                try: self.tc.cancel_order_by_id(od.id)
                except Exception: pass
            time.sleep(1.0)
            try: pos = self.tc.get_open_position(sym)
            except Exception: log("CLOSE", sym, "no position (stop/target already hit)", why); return
            q = abs(int(float(pos.qty))); side = OrderSide.SELL if float(pos.qty) > 0 else OrderSide.BUY
            sid = o["sid"] if o else "x"
            for k in range(3):     # 13 Dec 2026: a just-cancelled order can still hold the shares for a moment (7 Dec log: 'insufficient qty')
                try:
                    self.tc.submit_order(MarketOrderRequest(symbol=sym, qty=q, side=side, time_in_force=TimeInForce.CLS if moc else TimeInForce.DAY,
                                                            client_order_id=self.cid(sid, sym, "x")))
                    break
                except Exception as e2:
                    if k == 2 or "insufficient qty" not in str(e2): raise
                    log("CLOSE", sym, "shares still held by a cancelled order -> retry", k + 1); time.sleep(2.0)
            log("CLOSE", sym, q, why, "(market-on-close)" if moc else "")
            self.closed_syms = getattr(self, "closed_syms", set()) | {sym}; getattr(self, "pending_gross", {}).pop(sym, None)
            if moc: self.moc_exits = getattr(self, "moc_exits", set()) | {sym}   # safety flatten must not replace this order
        except Exception as e:
            log("close failed", sym, e)

    # ------------------------------------------------------------ strategies (evaluated on completed 5-min bars)
    def run_strategy(self, st, nowm):
        k, p = st["kind"], st.get("p", {})
        if k == "xsec":
            return self.s_xsec(st, nowm, p)
        if k == "auct":
            try: return self.s_auct(st, nowm, p)
            except Exception as e: log("strategy error", st["id"], e); self.done.add((st["id"], "*")); return
        if k == "rot":
            try: return self.s_rot(st, nowm, p)
            except Exception as e: log("strategy error", st["id"], e); self.done.add((st["id"], "*")); return
        for sym in st["symbols"]:
            if (st["id"], sym) in self.done or sym in self.open: continue
            g = self.bars.get(sym)
            if g is None or not len(g): continue
            try:
                getattr(self, "s_" + k)(st, sym, g, nowm, p)
            except Exception as e:
                log("strategy error", st["id"], sym, e)

    def s_orb(self, st, sym, g, nowm, p):
        nb = p["nbars"]
        if len(g) <= nb or nowm > hm(p.get("last_entry", "15:00")): return
        rng = g.iloc[:nb]; hi, lo = rng.high.max(), rng.low.min()
        last = g.iloc[-1]
        if last.name.hour * 60 + last.name.minute < 570 + 5 * nb: return
        side = 1 if last.close > hi and p["mode"] != "short" else -1 if last.close < lo and p["mode"] != "long" else 0
        if not side: return
        # only the FIRST break counts (as in the backtest): if an earlier bar already broke, skip for today
        post = g.iloc[nb:-1]
        if len(post) and ((post.close > hi).any() or (post.close < lo).any()):
            self.done.add((st["id"], sym)); return
        stop = (lo if side == 1 else hi) if p.get("stop", "range") == "range" else (hi + lo) / 2
        px = last.close; R = abs(px - stop)
        tgt = px + side * p["tR"] * R if p.get("tR") else None
        self.enter(st, sym, side, stop=stop, target=tgt, exit_tm=p.get("exit", "15:50"), why=f"ORB{nb*5} hi={hi:.2f} lo={lo:.2f}")

    def s_firstbar(self, st, sym, g, nowm, p):
        nb = p["nbars"]
        if len(g) < nb or len(g) > nb + 1: return
        f = g.iloc[:nb]; o0, cN = f.open.iloc[0], f.close.iloc[-1]
        if cN == o0: return
        side = 1 if cN > o0 else -1; px = cN
        stop = px - side * p.get("stopf", 1.0) * (f.high.max() - f.low.min())
        R = abs(px - stop)
        tgt = px + side * p["tR"] * R if p.get("tR") else None
        self.enter(st, sym, side, stop=stop, target=tgt, exit_tm=p.get("exit", "15:50"), why=f"first{nb*5}m")

    def s_gap(self, st, sym, g, nowm, p):
        if len(g) < 1 or len(g) > 2: return
        pc = self.prev_close.get(sym)
        if not pc: return
        gap = g.open.iloc[0] / pc - 1
        if abs(gap) < p["gmin"]: self.done.add((st["id"], sym)); return
        side = int(np.sign(gap)) * p["dir"]
        stop = None
        if p.get("stop_pct"): stop = g.close.iloc[-1] * (1 - side * p["stop_pct"])
        self.enter(st, sym, side, stop=stop, exit_tm=p.get("exit", "15:50"), why=f"gap {gap*100:+.2f}%")

    def s_imom(self, st, sym, g, nowm, p):
        if nowm < hm(p["hold_from"]) or nowm > hm(p["hold_from"]) + 10: return
        pc = self.prev_close.get(sym)
        a = g[g.tm < hm(p["sig_end"])]
        if not pc or not len(a): return
        r = a.close.iloc[-1] / pc - 1
        if abs(r) < p.get("thr", 0): self.done.add((st["id"], sym)); return
        self.enter(st, sym, 1 if r > 0 else -1, exit_tm=p.get("exit", "15:55"), why=f"r={r*100:+.2f}%")

    def s_vwap(self, st, sym, g, nowm, p):
        if nowm < hm(p["start"]) or nowm > hm(p["start"]) + 10: return
        a = g[g.tm < hm(p["start"])]
        if not len(a): return
        tp = (a.high + a.low + a.close) / 3; vw = (tp * a.volume).sum() / max(a.volume.sum(), 1)
        side = 1 if a.close.iloc[-1] > vw else -1
        if p.get("mode") == "revert": side = -side
        self.enter(st, sym, side, exit_tm=p.get("exit", "15:55"), why=f"vwap {vw:.2f}")

    def s_xsec(self, st, nowm, p):
        if nowm < hm(p["rank"]) or nowm > hm(p["rank"]) + 10 or st["id"] + "-ranked" in self.done: return
        rows = []
        for s in st["symbols"]:
            g = self.bars.get(s)
            if g is None or not len(g): continue
            a = g[g.tm < hm(p["rank"])]
            if len(a): rows.append((a.close.iloc[-1] / g.open.iloc[0] - 1, s))
        if len(rows) < 2 * p["k"] + 2: return
        self.done.add(st["id"] + "-ranked"); rows.sort()
        for side, grp in ((1, rows[-p["k"]:]), (-1, rows[:p["k"]])):
            if p.get("mode") == "rev": side = -side
            for r, s in grp: self.enter(st, s, side, exit_tm=p.get("exit", "15:55"), why=f"xsec r={r*100:+.2f}%")

    def s_rsi5(self, st, sym, g, nowm, p):
        """5-min RSI(n) extreme -> fade it, hold `hold` bars. May trade the same symbol again after the exit."""
        if len(g) < p["n"] + 2 or nowm > hm("15:30"): return
        d = g.close.diff(); up = d.clip(lower=0).rolling(p["n"]).mean(); dn = (-d.clip(upper=0)).rolling(p["n"]).mean()
        r = float((100 - 100 / (1 + up / dn.replace(0, np.nan))).iloc[-1]) if dn.iloc[-1] else 100.0
        if np.isnan(r) or p["lo"] <= r <= 100 - p["lo"]: return
        ex = nowm + 5 * p["hold"]
        self.enter(st, sym, 1 if r < p["lo"] else -1, exit_tm=f"{ex // 60}:{ex % 60:02d}", why=f"RSI{p['n']}={r:.0f}")
        self.done.discard((st["id"], sym))          # repeatable

    def mr_state(self, sym, g):
        """today's IBS and RSI2 (Wilder alpha 1/2) using the last price as today's close; SMA200 of daily closes."""
        hist = self.daily_close.get(sym)
        if hist is None or len(hist) < 210 or not len(g): return None
        hi, lo, c = float(g.high.max()), float(g.low.min()), float(self.price(sym) or g.close.iloc[-1])
        ibs = (c - lo) / (hi - lo) if hi > lo else 0.5
        cl = pd.Series(np.r_[hist, c]); d = cl.diff(); up = d.clip(lower=0).ewm(alpha=0.5).mean(); dn = (-d.clip(upper=0)).ewm(alpha=0.5).mean()
        rsi = float(100 - 100 / (1 + up.iloc[-1] / dn.iloc[-1])) if dn.iloc[-1] > 0 else 100.0
        return dict(ibs=ibs, rsi=rsi, sma200=float(cl.iloc[-200:].mean()), c=c)

    def s_mrd(self, st, sym, g, nowm, p):
        """DAILY mean reversion (the family that survived the brute force): at ~15:50 NY buy if IBS < ibs or
        (RSI2 < rsi and above SMA200). Exit at ~15:50 on a later day when IBS > exit_ibs or RSI2 > 70 or held > max_hold days.
        Slot size = equity / number of symbols * lev."""
        at = self.hm(p.get("at", "15:50"))
        if not (at <= nowm <= at + 6): return
        m = self.mr_state(sym, g)
        if not m: return
        sig = m["ibs"] < p["ibs"] or (m["rsi"] < p["rsi"] and m["c"] > m["sma200"])
        log(f"MRD {sym}: IBS {m['ibs']:.2f} RSI2 {m['rsi']:.0f} {'>' if m['c'] > m['sma200'] else '<'}SMA200 -> {'BUY' if sig else 'no'}")
        if sig:
            st2 = dict(st); st2["frac"] = float(p.get("lev", 1.0)) / len(st["symbols"])
            self.enter(st2, sym, 1, exit_tm=None, daily=True, why=f"IBS {m['ibs']:.2f} RSI2 {m['rsi']:.0f}")
            if sym in self.open: self.ledger.setdefault("open_daily", {})[sym] = {"sid": st["id"], "since": str(self.today), "days": 0}
        self.done.add((st["id"], sym))

    def mrd_exits(self, nowm):
        cfg_by = {s["id"]: s for s in self.cfg["strategies"]}
        for sym, rec in list(self.ledger.get("open_daily", {}).items()):
            st = cfg_by.get(rec["sid"])
            if not st or st["kind"] != "mrd" or rec.get("since") == str(self.today) or rec.get("checked") == str(self.today): continue
            at = self.hm(st["p"].get("at", "15:50"))
            if not (at <= nowm <= at + 6): continue
            g = self.bars.get(sym); m = self.mr_state(sym, g) if g is not None else None
            if not m: continue
            rec["checked"] = str(self.today); rec["days"] = rec.get("days", 0) + 1
            again = m["ibs"] < st["p"]["ibs"] or (m["rsi"] < st["p"]["rsi"] and m["c"] > m["sma200"])
            if again:                                   # entry signal again today -> keep holding (as in the backtest)
                rec["days"] = 0; log(f"MRD keep {sym}: signal again (IBS {m['ibs']:.2f} RSI2 {m['rsi']:.0f})")
                self.done.add((rec["sid"], sym)); continue
            if m["ibs"] > st["p"]["exit_ibs"] or m["rsi"] > 70 or rec["days"] >= st["p"]["max_hold"]:
                if sym not in self.open: self.open[sym] = dict(sid=rec["sid"], side=1, qty=0, exit_tm=None, daily=True)
                why = f"MRD exit: IBS {m['ibs']:.2f} RSI2 {m['rsi']:.0f} day {rec['days']}"
                if self.moc_ok(st): self.close(sym, why, moc=True)      # 13 Dec 2026: only when p.moc (old call otherwise)
                else: self.close(sym, why)
                self.ledger["open_daily"].pop(sym, None)
                self.done.add((rec["sid"], sym))          # no same-day re-entry after an exit
            else:
                log(f"MRD hold {sym}: IBS {m['ibs']:.2f} RSI2 {m['rsi']:.0f} day {rec['days']}")
                self.done.add((rec["sid"], sym))

    # ------------------------------------------------------------ 11 Dec 2026: turn-of-month (GLD)
    def trading_days(self):
        """Alpaca trading calendar around today (cached): list of dates."""
        if getattr(self, "_tdays", None) is None:
            from alpaca.trading.requests import GetCalendarRequest
            cal = self.tc.get_calendar(GetCalendarRequest(start=self.today - timedelta(days=10), end=self.today + timedelta(days=45)))
            self._tdays = sorted(c.date for c in cal)
        return self._tdays

    def tom_dates(self, today, tdays, pre=1, post=3):
        """(entry_today?, exit_date): enter at the close of the pre-th last trading day of the month,
        exit at the close of the post-th trading day of the next month (same as research/brute/bf.py 'tom')."""
        month_days = [d for d in tdays if (d.year, d.month) == (today.year, today.month)]
        nxt = [d for d in tdays if (d.year, d.month) > (today.year, today.month)]
        if len(month_days) < pre or len(nxt) < post: return False, None
        if post <= 0:   # 13 Dec 2026: month-end window (e.g. pre=4, post=0 -> hold the last 3 trading days, exit on the last day)
            return today == month_days[-pre], month_days[-1]
        return today == month_days[-pre], nxt[post - 1]

    def s_tom(self, st, sym, g, nowm, p):
        """Buy GLD at ~15:50 NY on the last trading day of the month, sell at ~15:50 on the 3rd trading day of the next month.
        Backtest 2016-2026 next to MRD (w=0.33): Sharpe 1.35 -> 1.47, max DD -19.3% -> -16.8%, train AND test better, corr ~0."""
        at = self.hm(p.get("at", "15:50"))
        if not (at <= nowm <= at + 6): return
        try: go, ex = self.tom_dates(self.today, self.trading_days(), int(p.get("pre", 1)), int(p.get("post", 3)))
        except Exception as e: log("TOM calendar failed", e); return
        ym = f"{self.today.year}-{self.today.month:02d}"
        if not go and int(p.get("post", 3)) <= 0 and p.get("catchup", False):
            # 13 Dec 2026: month-end window catch-up. If the engine missed the entry day (late/missing cron), buy on a later
            # window day except the last one (research: 2-day window still positive, m3_tlt_monthend_robust.md).
            try:
                md = [d for d in self.trading_days() if (d.year, d.month) == (self.today.year, self.today.month)]
                pre = int(p.get("pre", 1))
                late = len(md) >= pre and self.today in md[-pre + 1:-1]
            except Exception: late = False
            if late and self.ledger.get("tom_month", {}).get(st["id"]) != ym and sym not in self.ledger.get("open_daily", {}):
                go, ex = True, md[-1]; log(f"TOM {sym} ({st['id']}): entry day was missed -> catch-up today")
        log(f"TOM {sym} ({st['id']}): entry day (pre={p.get('pre', 1)})={go} -> {'BUY, exit ' + str(ex) if go else 'no'}")
        if not go: self.done.add((st["id"], sym)); return
        st2 = dict(st); st2["frac"] = float(p.get("w", 0.33))
        self.enter(st2, sym, 1, exit_tm=None, daily=True, why="turn of month")
        if sym in self.open:
            self.ledger.setdefault("open_daily", {})[sym] = {"sid": st["id"], "since": str(self.today), "exit": str(ex)}
            self.ledger.setdefault("tom_month", {})[st["id"]] = ym
        self.done.add((st["id"], sym))

    def tom_exits(self, nowm):
        cfg_by = {s["id"]: s for s in self.cfg["strategies"]}
        for sym, rec in list(self.ledger.get("open_daily", {}).items()):
            st = cfg_by.get(rec["sid"])
            if not st or st["kind"] not in ("tom", "auct") or rec.get("since") == str(self.today): continue
            at = self.hm(st.get("p", {}).get("at", "15:50"))
            if not (at <= nowm <= at + 6): continue
            if rec.get("exit") and str(self.today) >= rec["exit"]:
                if st["kind"] == "auct":     # 12 Dec 2026: next auction's window starts today (e.g. Feb bond + TIPS) -> roll, no cover+reshort
                    try: go, a, _ = self.auct_window(self.today, self.trading_days(), self.auction_dates(st.get("p", {})), int(st.get("p", {}).get("pre", 5)))
                    except Exception: go, a = False, None
                    if go and str(a) > rec["exit"]:
                        log(f"AUCT {sym}: next auction {a} window starts today -> keep the short"); rec["exit"] = str(a)
                        self.ledger.setdefault("auct_last", {})[rec["sid"]] = str(a); self.done.add((rec["sid"], sym)); continue
                if sym not in self.open: self.open[sym] = dict(sid=rec["sid"], side=1, qty=0, exit_tm=None, daily=True)
                self.close(sym, f"TOM exit ({st['id']}, planned {rec['exit']})"); self.ledger["open_daily"].pop(sym, None)
            self.done.add((rec["sid"], sym))

    # ------------------------------------------------------------ 12 Dec 2026: pre-auction Treasury short (research/mission/m3_auction_*.md)
    def auct_window(self, today, tdays, dates, pre=5):
        """(enter_today, auction_date, late): the short is held over return days -4..0 of each 30-year auction, i.e. entered at the
        close of trading day -pre (= -5) and closed at the close of the auction day. late=True when today is inside the window
        after the entry day (catch-up). Only auctions inside the known calendar count."""
        for a in sorted(dates):
            if a <= today or a not in tdays: continue      # auction day itself is never an entry (a later auction may be)
            i = tdays.index(a)
            if i - pre < 0: return False, None, False
            ent = tdays[i - pre]
            if today == ent: return True, a, False
            if ent < today < a: return True, a, True
            return False, None, False
        return False, None, False

    def auction_dates(self, p):
        if getattr(self, "_auct", None) is None:
            from datetime import date as _d
            try:
                raw = json.load(open(os.path.join(ROOT, p.get("dates_file", "research/brute/auctions_30y.json"))))["dates"]
                self._auct = [_d.fromisoformat(x) for x in raw]
            except Exception as e:
                log("auction dates missing", e); self._auct = []
            if not DRY:      # 12 Dec 2026: add what TreasuryDirect lists as upcoming (covers a stale file; ~1-2 weeks ahead)
                try:
                    import auction_dates as _ad
                    extra = [_d.fromisoformat(x) for x in _ad.upcoming_30y()]
                    new = sorted(set(extra) - set(self._auct))
                    if new: log(f"AUCT: TreasuryDirect upcoming adds {new}")
                    keep = [d for d in self._auct if not any(0 < abs((d - x).days) <= 5 for x in extra)]   # moved date -> official one wins
                    self._auct = sorted(set(keep) | set(extra))
                except Exception as e:
                    log("AUCT upcoming fetch failed", e)
            if not [d for d in self._auct if d > self.today + timedelta(days=21)]:
                log("WARNING auction date list runs out within 3 weeks -> run tools/auction_dates.py")
        return self._auct

    def s_auct(self, st, nowm, p):
        """Short long Treasuries (w of equity, default 0.5) from ~15:50 on trading day -5 to ~15:50 on the auction day of each
        30-year Treasury auction (new supply pushes prices down before the auction; Lou, Yan, Zhang 2013). Backtest next to
        core + tme: Sharpe +0.05/+0.17/+0.06 (2006-12/13-19/20-26), placebo windows negative. Catch-up: a missed entry day
        is made up on a later window day before the auction day. One trade per auction (ledger auct_last)."""
        key = (st["id"], "*")
        if key in self.done: return
        at = self.hm(p.get("at", "15:50"))
        if not (at <= nowm <= at + 6): return
        self.done.add(key)
        tdays = self.trading_days()
        go, a, late = self.auct_window(self.today, tdays, self.auction_dates(p), int(p.get("pre", 5)))
        held = [s for s, r in self.ledger.get("open_daily", {}).items() if r.get("sid") == st["id"]]
        if not go: log(f"AUCT: no window today (held {held or 'none'})"); return
        if held or self.ledger.get("auct_last", {}).get(st["id"]) == str(a):
            log(f"AUCT: auction {a} already traded/held"); return
        if late and not p.get("catchup", True): return
        st2 = dict(st); st2["frac"] = float(p.get("w", 0.5))
        for sym in st["symbols"]:                    # first symbol that is free and shortable (SPTL, else SCHQ)
            if sym in self.open: continue
            if not DRY:
                try:
                    asset = self.tc.get_asset(sym)
                    if not (asset.shortable and asset.easy_to_borrow): log(f"AUCT: {sym} not shortable/ETB"); continue
                except Exception as e:
                    log("AUCT asset check failed", sym, e); continue
            self.enter(st2, sym, -1, exit_tm=None, daily=True, why=f"pre-auction short, auction {a}{' (catch-up)' if late else ''}")
            if sym in self.open:
                self.ledger.setdefault("open_daily", {})[sym] = {"sid": st["id"], "since": str(self.today), "exit": str(a)}
                self.ledger.setdefault("auct_last", {})[st["id"]] = str(a)
            return

    # ------------------------------------------------------------ 12 Dec 2026: PEAD (post-earnings drift), see tools/pead.py
    def load_pead(self):
        self.releases = {}
        sts = [s for s in self.cfg["strategies"] if s["kind"] == "pead"]
        if not sts: return
        try:
            import pead
            syms = list(dict.fromkeys(x for st in sts for x in st["symbols"]))   # 12 Dec 2026 pm: all pead sleeves (pead + pead_wide)
            self.releases = pead.load_releases(syms, self.today, log=log)
        except Exception as e:
            log("PEAD load failed (strategy idle today)", e)

    def s_pead(self, st, sym, g, nowm, p):
        at = self.hm(p.get("at", "15:50"))
        if not (at <= nowm <= at + 6): return
        rel = getattr(self, "releases", {}).get(sym)
        if not rel: self.done.add((st["id"], sym)); return
        import pead
        rel = self.pead_refresh(sym, rel)
        pead_ids = {x["id"] for x in self.cfg["strategies"] if x["kind"] == "pead"}   # 12 Dec 2026 pm: one shared max_open
        n_open = sum(1 for r in self.ledger.get("open_daily", {}).values() if r.get("sid") in pead_ids)
        px = self.price(sym); o = float(g.open.iloc[0]); pc = self.prev_close.get(sym)
        for ts, sp in rel:
            ok, why = pead.signal(self.today, ts, self.trading_days(), o, pc, px, sp, float(p.get("gap", 0.05)))
            late = False
            if not ok and "not today" in why:
                ok, why, wl = self.pead_catchup(sym, ts, sp, p)
                late = ok
            if ok or "not today" not in why: log(f"PEAD {sym}: {why} -> {'BUY' if ok else 'no'}")
            if not ok: continue
            if n_open >= int(p.get("max_open", 5)): log(f"PEAD {sym}: max_open {p.get('max_open', 5)} reached, skip"); break
            st2 = dict(st); st2["frac"] = wl if late else pead.weight(o, pc, sp, p)
            if st2["frac"] <= 0: log(f"PEAD {sym}: weak event, sleeve {st['id']} trades strong events only -> no"); break
            self.enter(st2, sym, 1, exit_tm=None, daily=True, why=why)
            if sym in self.open: self.ledger.setdefault("open_daily", {})[sym] = {"sid": st["id"], "since": str(self.today), "days": 0}
            break
        self.done.add((st["id"], sym))

    def pead_refresh(self, sym, rel):
        """13 Dec 2026: releases are loaded when the job starts (~15:00 NY after hand-overs, or earlier). A release whose reaction
        day is today but that has no EPS surprise yet (Yahoo not updated at load time) is fetched once more at the decision
        time, so a pre-open report is not skipped as 'no EPS surprise yet'. Any error -> keep the old rows."""
        try:
            import pead
            tds = self.trading_days()
            stale = [ts for ts, sp in rel if (sp is None or sp != sp) and pead.reaction_day(ts, tds) == self.today]
            done = getattr(self, "_pead_refetched", set())
            if not stale or sym in done: return rel
            done.add(sym); self._pead_refetched = done
            new = pead.load_releases([sym], self.today, log=log).get(sym)
            if new:
                log(f"PEAD {sym}: release without EPS surprise at load -> re-fetched: {[(str(t), sp) for t, sp in new]}")
                self.releases[sym] = new
                return new
        except Exception as e:
            log(f"PEAD {sym}: re-fetch failed ({e}), keeping loaded rows")
        return rel

    def pead_catchup(self, sym, ts, sp, p):
        """12 Dec 2026 pm (research/mission/pead_late.md): the engine did NOT run on the previous trading day (no ledger day)
        and that day was the reaction day -> judge the signal on that day's daily bar (open, close vs the close before) and buy
        today, STRONG events only (1 day late keeps ~60-90% of the strong edge; weak events lose it). Returns (ok, why, weight)."""
        try:
            import pead
            if not p.get("catchup", True): return False, "catch-up off", 0.0
            tds = self.trading_days(); prev = max(d for d in tds if d < self.today)
            if str(prev) in self.ledger.get("days", {}): return False, "reaction day was a run day, not today", 0.0
            dc, do = self.daily_close.get(sym), getattr(self, "daily_open", {}).get(sym)
            if dc is None or do is None or len(dc) < 2: return False, "no daily bars for catch-up, not today", 0.0
            if getattr(self, "daily_last", {}).get(sym) != prev: return False, "daily bar of the reaction day missing, not today", 0.0
            ok, why = pead.signal(prev, ts, tds, float(do[-1]), float(dc[-2]), float(dc[-1]), sp, float(p.get("gap", 0.05)))
            if not ok: return False, f"catch-up {prev}: {why}", 0.0
            q = dict(p); q["w_weak"] = 0.0
            w = pead.weight(float(do[-1]), float(dc[-2]), sp, q)
            if w <= 0: return False, f"catch-up {prev}: weak event, strong only when late", 0.0
            return True, f"CATCH-UP (engine missed {prev}): {why}", w
        except Exception as e:
            return False, f"catch-up error {e}, not today", 0.0

    def held_tdays(self, since):
        """trading days after the entry day `since` (ISO date) up to today, from the Alpaca calendar; None on any error."""
        try:
            from alpaca.trading.requests import GetCalendarRequest
            from datetime import date as _date
            d0 = _date.fromisoformat(str(since))
            cal = self.tc.get_calendar(GetCalendarRequest(start=d0, end=self.today))
            return sum(1 for c in cal if d0 < c.date <= self.today)
        except Exception:
            return None

    def pead_exits(self, nowm):
        cfg_by = {s["id"]: s for s in self.cfg["strategies"]}
        for sym, rec in list(self.ledger.get("open_daily", {}).items()):
            st = cfg_by.get(rec["sid"])
            if not st or st["kind"] != "pead" or rec.get("since") == str(self.today) or rec.get("checked") == str(self.today): continue
            at = self.hm(st.get("p", {}).get("at", "15:50"))
            if not (at <= nowm <= at + 6): continue
            rec["checked"] = str(self.today); n = rec.get("days", 0) + 1
            cal_n = self.held_tdays(rec.get("since"))          # 12 Dec 2026: count missed run days too (engine off / late cron)
            if cal_n is not None and cal_n > n:
                log(f"PEAD {sym}: {cal_n - n} missed trading day(s) counted (since {rec.get('since')})"); n = cal_n
            rec["days"] = n
            if rec["days"] >= int(st.get("p", {}).get("hold", 40)):
                if sym not in self.open: self.open[sym] = dict(sid=rec["sid"], side=1, qty=0, exit_tm=None, daily=True)
                self.close(sym, f"PEAD exit after {rec['days']} days"); self.ledger["open_daily"].pop(sym, None)
            else:
                log(f"PEAD hold {sym}: day {rec['days']}/{st.get('p', {}).get('hold', 40)}")
            self.done.add((rec["sid"], sym))

    # ------------------------------------------------------------ 12 Dec 2026: monthly bond/gold rotation (research/mission/m3_rot_*.md)
    def s_rot(self, st, nowm, p):
        """At ~15:50 NY on the LAST trading day of the month: mom = price / close `lb` trading days ago - 1 for each symbol
        (TLT, IAU). Hold the best one if its mom > 0, else nothing. Weight w of equity. ~2.4 switches/yr.
        Also decides on the first run ever and when a month-end was missed (ledger rot_last). Never exits otherwise.
        Backtest next to MRD+TOM, w 0.5: 2006-15 (MRD unseen) Sharpe 0.68 -> 0.96, t 3.04; 2016-26 1.47 -> 1.52."""
        key = (st["id"], "*")
        if key in self.done: return
        at = self.hm(p.get("at", "15:50"))
        if not (at <= nowm <= at + 6): return
        self.done.add(key)
        tdays = self.trading_days()
        month_days = [d for d in tdays if (d.year, d.month) == (self.today.year, self.today.month)]
        is_last = bool(month_days) and self.today == month_days[-1]
        prev_m = f"{(self.today.replace(day=1) - timedelta(days=1)):%Y-%m}"
        last = self.ledger.get("rot_last")
        if not (is_last or last is None or last < prev_m):
            held = [s for s, r in self.ledger.get("open_daily", {}).items() if r.get("sid") == st["id"]]
            log(f"ROT: not month-end, hold {held or 'cash'}"); return
        lb = int(p.get("lb", 126)); mom = {}
        adj = self.adjusted_closes(st["symbols"])           # total return (dividends) like the backtest; falls back to raw
        for sym in st["symbols"]:
            h = adj.get(sym, self.daily_close.get(sym)); px = self.price(sym)
            if h is None or len(h) < lb or not px: log(f"ROT: no data for {sym} -> no decision today"); return
            mom[sym] = px / float(h[-lb]) - 1
        best = max(mom, key=mom.get); target = best if mom[best] > 0 else None
        cur = [s for s, r in self.ledger.get("open_daily", {}).items() if r.get("sid") == st["id"]]
        log("ROT momentum " + ", ".join(f"{k} {v*100:+.1f}%" for k, v in mom.items()) + f" -> target {target or 'cash'}, held {cur or 'cash'}")
        for sym in cur:
            if sym != target:
                if sym not in self.open: self.open[sym] = dict(sid=st["id"], side=1, qty=0, exit_tm=None, daily=True)
                self.close(sym, f"ROT switch -> {target or 'cash'}"); self.ledger["open_daily"].pop(sym, None)
        if target and target not in cur:
            st2 = dict(st); st2["frac"] = float(p.get("w", 0.5))
            self.enter(st2, target, 1, exit_tm=None, daily=True, why=f"ROT mom {mom[target]*100:+.1f}%")
            if target in self.open: self.ledger.setdefault("open_daily", {})[target] = {"sid": st["id"], "since": str(self.today)}
            else: return                                  # order failed -> try again next run (rot_last not set)
        self.ledger["rot_last"] = f"{self.today:%Y-%m}" if is_last else prev_m

    def adjusted_closes(self, syms):
        """Dividend-adjusted daily closes (before today) for a few symbols; {} on any error (caller uses raw closes)."""
        try:
            from alpaca.data.requests import StockBarsRequest
            from alpaca.data.timeframe import TimeFrame
            from alpaca.data.enums import DataFeed, Adjustment
            start = datetime.combine(self.today - timedelta(days=430), dtime(0, 0), NY); end = datetime.combine(self.today, dtime(0, 0), NY)
            df = None
            for feed in (DataFeed.SIP, DataFeed.IEX):
                try:
                    df = self.dc.get_stock_bars(StockBarsRequest(symbol_or_symbols=list(syms), timeframe=TimeFrame.Day, start=start, end=end,
                                                                 feed=feed, adjustment=Adjustment.ALL)).df; break
                except Exception as e:
                    log("ROT adjusted fetch failed", feed, e)
            if df is None: return {}
            out = {}
            for s in df.index.get_level_values(0).unique():
                x = df.xs(s, level=0); x = x[x.index.tz_convert(NY).date < self.today]
                if len(x) > 200: out[s] = x.close.astype(float).values
            log(f"ROT adjusted closes: {sorted(out)}")
            return out
        except Exception as e:
            log("ROT adjusted closes failed, using raw", e); return {}

    def s_ibs(self, st, sym, g, nowm, p):
        """daily: buy near the close if today's IBS < thr; exit next day near the close."""
        if not (self.hm(p.get("at", "15:50")) <= nowm <= self.hm(p.get("at", "15:50")) + 6): return
        hi, lo, c = g.high.max(), g.low.min(), g.close.iloc[-1]
        if hi <= lo: return
        ibs = (c - lo) / (hi - lo)
        if ibs < p["thr"]:
            self.enter(st, sym, 1, exit_tm=None, daily=True, why=f"IBS {ibs:.2f}")
            self.ledger.setdefault("open_daily", {})[sym] = {"sid": st["id"], "since": str(self.today)}
        else:
            self.done.add((st["id"], sym))

    # ------------------------------------------------------------ main loop
    def adopt_open(self):
        """After a hand-over (new job): re-attach open positions to strategies via the entry order's client id."""
        from alpaca.trading.requests import GetOrdersRequest
        from alpaca.trading.enums import QueryOrderStatus
        try:
            ods = self.tc.get_orders(GetOrdersRequest(status=QueryOrderStatus.ALL, after=datetime.combine(self.today, dtime(4, 0), NY), limit=500))
        except Exception as e:
            log("adopt failed", e); return
        sid_of = {}
        for od in ods:
            c = od.client_order_id or ""
            if c.startswith(self.tag + "-"):
                _, sid, sym, kind = c.split("-", 3)
                self.n_orders = max(self.n_orders, int("".join(ch for ch in kind if ch.isdigit()) or 0))
                kd = {x["id"]: x["kind"] for x in self.cfg["strategies"]}.get(sid)
                if kind.startswith("e"):
                    sid_of[sym] = sid
                    if kd != "rsi5": self.done.add((sid, sym))
        cfg_by = {s["id"]: s for s in self.cfg["strategies"]}
        positions = list(self.tc.get_all_positions())
        self.prune_phantoms({p.symbol for p in positions}, cfg_by)
        for pos in positions:
            s = pos.symbol; sid = sid_of.get(s) or self.ledger.get("open_daily", {}).get(s, {}).get("sid")
            if not sid: continue
            st = cfg_by.get(sid, {}); daily = st.get("kind") in ("ibs", "mrd", "tom", "pead", "rot", "auct")
            self.open[s] = dict(sid=sid, side=1 if float(pos.qty) > 0 else -1, qty=abs(int(float(pos.qty))),
                                exit_tm=None if daily else st.get("p", {}).get("exit", "15:50"), daily=daily)
        log("adopted open", self.open)

    def prune_phantoms(self, held, cfg_by):
        """13 Dec 2026 (run G): an entry can be accepted and then rejected/cancelled later (no buying power, short not
        locatable). Its ledger record stayed: a phantom PEAD hold took one of the 5 shared slots for 40 days, and a
        phantom auct short set auct_last, which blocked the catch-up. At startup, records from EARLIER days whose symbol
        is not held at all are dropped (and auct_last cleared, so a later window day can retry). Live only (DRY tests
        stub the broker without positions)."""
        if DRY: return
        od = self.ledger.get("open_daily", {})
        for sym, rec in list(od.items()):
            if sym in held or str(rec.get("since", "")) >= str(self.today): continue
            od.pop(sym, None)
            kd = cfg_by.get(rec.get("sid"), {}).get("kind")
            if kd == "auct": self.ledger.get("auct_last", {}).pop(rec.get("sid"), None)
            log(f"PHANTOM record dropped: {sym} ({rec.get('sid')}, since {rec.get('since')}) is not held")

    def time_exits(self, nowm):
        for sym, o in list(self.open.items()):
            if o.get("daily"):
                if {x["id"]: x["kind"] for x in self.cfg["strategies"]}.get(o["sid"]) in ("mrd", "tom", "pead", "rot", "auct"): continue
                since = self.ledger.get("open_daily", {}).get(sym, {}).get("since")
                if since and since != str(self.today) and nowm >= self.hm("15:50"):
                    self.close(sym, "daily exit (next day close)"); self.ledger["open_daily"].pop(sym, None)
                continue
            if o.get("exit_tm") and nowm >= self.hm(o["exit_tm"]): self.close(sym, f"time exit {o['exit_tm']}")
        if nowm >= self.hm(self.cfg.get("flatten", "15:52")) and not getattr(self, "flattened", False):
            daily = set(self.ledger.get("open_daily", {}))
            for sym, o in list(self.open.items()):
                if not o.get("daily"): self.close(sym, "end of day flatten")
            try:
                for pos in self.tc.get_all_positions():          # safety net: anything left that is not a daily hold
                    if pos.symbol in getattr(self, "moc_exits", set()): continue   # 13 Dec 2026: MOC exit already queued
                    if pos.symbol not in daily and not (self.open.get(pos.symbol, {}).get("daily")):
                        self.open.setdefault(pos.symbol, dict(sid="x", side=1, qty=0, exit_tm=None, daily=False)); self.close(pos.symbol, "safety flatten")
                self.flattened = True
            except Exception as e:
                log("safety flatten failed", e)

    def sync_closed(self):
        """Drop symbols whose position was closed by a stop/target leg."""
        if DRY or not self.open: return
        try: held = {p.symbol for p in self.tc.get_all_positions()}
        except Exception: return
        for sym in list(self.open):
            if self.open[sym].get("tif") == "cls": continue      # 13 Dec 2026: pending market-on-close entry
            if sym not in held and time.time() - self.open[sym].setdefault("t", time.time()) > 45:
                o = self.open.pop(sym); log("CLOSED by stop/target", sym, o["sid"])
        for sym in self.open: self.open[sym].setdefault("t", time.time())

    def commit(self, msg):
        if os.environ.get("GITHUB_ACTIONS") != "true" or DRY: return
        try:
            json.dump(self.ledger, open(LEDGER, "w"), indent=1)
            subprocess.run("git add logs/bf_live state/bf_ledger.json && git commit -qm \"%s\" && "
                           "for i in 1 2 3; do git pull -q --rebase && git push -q && break; sleep 3; done" % msg, shell=True, cwd=ROOT, timeout=90)
        except Exception as e:
            log("commit failed", e)

    def today_session(self):
        """13 Dec 2026: (trading_day, close_minute_NY) from the Alpaca calendar; (None, None) if unknown.
        Jobs may now start long before the open (late GitHub crons + hand-over chain), when clock.next_close says nothing
        about today's early close, so the half-day shift and holidays come from the calendar."""
        try:
            from alpaca.trading.requests import GetCalendarRequest
            cal = [c for c in self.tc.get_calendar(GetCalendarRequest(start=self.today, end=self.today)) if c.date == self.today]
            if not cal: return False, None
            c = cal[0].close
            if getattr(c, "tzinfo", None) is not None: c = c.astimezone(NY)
            return True, c.hour * 60 + c.minute
        except Exception as e:
            log("calendar check failed (continuing)", e); return None, None

    def run(self):
        clock = self.tc.get_clock()
        self.shift = close_shift(clock)
        trading, close_m = self.today_session()
        if trading is False and not clock.is_open:
            log(f"market closed today {self.today} (calendar) -> nothing to do"); return "closed"
        if not self.shift and close_m and not clock.is_open:
            self.shift = max(0, min(390, 16 * 60 - close_m))
            if self.shift: log(f"EARLY CLOSE today from the calendar: close {close_m // 60}:{close_m % 60:02d} NY")
        if self.shift: log(f"EARLY CLOSE today: close-anchored times move {self.shift} min earlier (MRD at {self.hm('15:50') // 60}:{self.hm('15:50') % 60:02d})")
        log(f"=== bf_live {self.cfg['name']} | {len(self.cfg['strategies'])} strategies, {len(self.syms)} symbols | market open={clock.is_open} | equity used {self.equity():,.0f} ===")
        if self.cfg.get("liquidate_first") and os.environ.get("BF_FIRST", "false") == "true" and not DRY:
            self.tc.cancel_orders(); time.sleep(2)
            for pos in self.tc.get_all_positions():
                try: self.tc.close_position(pos.symbol); log("liquidated", pos.symbol, pos.qty)
                except Exception as e: log("liquidate failed", pos.symbol, e)
            self.cfg["liquidate_first"] = False
        self.fetch_daily(); self.adopt_open()
        self.load_pead()
        self.started = True        # 13 Dec 2026 (run G): past startup -> main() never re-runs this job
        last_commit = time.time()
        while True:
            now = datetime.now(NY); nowm = now.hour * 60 + now.minute
            if (time.time() - T0) / 60 > MAX_MIN:
                log("job time limit -> hand over"); self.commit("bf_live hand-over"); return "handover"
            if nowm >= self.hm("16:02"):
                log("session over"); break
            if nowm < 9 * 60 + 30:
                time.sleep(20); continue
            slot = (nowm - 570) // 5
            if slot != self.last_fetch_slot and now.second >= 4:
                if self.fetch_bars():
                    self.last_fetch_slot = slot
                    self.mrd_exits(nowm); self.tom_exits(nowm); self.pead_exits(nowm)
                    if nowm < self.hm(self.cfg.get("last_entry", "15:52")):
                        for st in self.cfg["strategies"]: self.run_strategy(st, nowm)
            self.late_pass(nowm)
            self.sync_closed(); self.time_exits(nowm)
            if time.time() - last_commit > 600: self.commit(f"bf_live {now:%H:%M}"); last_commit = time.time()
            time.sleep(15)
        self.report(); self.commit("bf_live day report"); return "done"

    def late_pass(self, nowm):
        """12 Dec 2026: optional extra pass close to the bell (cfg "late_pass": "15:58"), because the backtests trade AT the close
        and a 15:50 MRD entry was ~9-13 bp worse than the close (research/mission/m1_exec_1550.md). Only strategies whose
        p.at equals late_pass run here (once): fresh bars + latest trade, then that sleeve's exits and entries. Off when unset."""
        lp = self.cfg.get("late_pass")
        if not lp or getattr(self, "late_ran", False) or nowm < self.hm(lp) or nowm >= self.hm("16:00"): return
        self.late_ran = True
        sts = [st for st in self.cfg["strategies"] if st.get("p", {}).get("at") == lp]
        if not sts: return
        log(f"late pass {lp}: {[st['id'] for st in sts]}")
        try: self.fetch_bars()
        except Exception as e: log("late pass bar fetch failed", e)
        kinds = {st["kind"] for st in sts}
        if "mrd" in kinds: self.mrd_exits(nowm)
        if kinds & {"tom", "auct"}: self.tom_exits(nowm)
        if "pead" in kinds: self.pead_exits(nowm)
        for st in sts: self.run_strategy(st, nowm)

    def report(self):
        from alpaca.trading.requests import GetOrdersRequest
        from alpaca.trading.enums import QueryOrderStatus
        ods = self.tc.get_orders(GetOrdersRequest(status=QueryOrderStatus.ALL, after=datetime.combine(self.today, dtime(4, 0), NY), limit=500, nested=True))
        rows = []
        def fills(od):
            out = []
            if od.filled_qty and float(od.filled_qty) > 0: out.append((od.symbol, od.side.value, float(od.filled_qty), float(od.filled_avg_price), od.client_order_id or ""))
            for leg in (od.legs or []): out += fills(leg)
            return out
        for od in ods:
            sid = (od.client_order_id or "").split("-")[1] if (od.client_order_id or "").startswith(self.tag + "-") else None
            for f in fills(od):
                rows.append(dict(sid=sid, sym=f[0], side=f[1], qty=f[2], px=f[3], cid=f[4]))
        df = pd.DataFrame(rows)
        if not len(df):
            log("no fills today")
            if self.cfg.get("virtual_equity"): self.record_equity_day(self.equity())
            return
        df["sid"] = df.groupby("sym")["sid"].transform(lambda s: s.ffill().bfill())
        df["cash"] = np.where(df.side == "buy", -1, 1) * df.qty * df.px
        df["sq"] = np.where(df.side == "buy", 1, -1) * df.qty
        g = df.groupby(["sid", "sym"]).agg(cash=("cash", "sum"), netq=("sq", "sum"), n=("qty", "size")).reset_index()
        g = g[g.netq == 0]   # only round trips
        by = g.groupby("sid").agg(trades=("sym", "size"), pnl=("cash", "sum"), wins=("cash", lambda x: (x > 0).sum())).reset_index().sort_values("pnl", ascending=False)
        d = os.path.join(ROOT, "logs/bf_live"); os.makedirs(d, exist_ok=True)
        df.to_csv(os.path.join(d, f"{self.today}_fills.csv"), index=False)
        g.to_csv(os.path.join(d, f"{self.today}_roundtrips.csv"), index=False)
        with open(os.path.join(d, f"{self.today}_report.md"), "w") as f:
            f.write(f"# bf_live {self.cfg['name']} {self.today}\n\nRound trips: {len(g)}, P&L ${g.cash.sum():,.2f}\n\n" + by.to_markdown(index=False) + "\n")
        day_pnl = float(g.cash.sum())
        log(f"DAY P&L ${day_pnl:,.2f} over {len(g)} round trips"); log("\n" + by.to_string())
        if self.cfg.get("virtual_equity"):
            ve = self.equity(); self.record_equity_day(ve)
            log(f"VIRTUAL ACCOUNT at close: ${ve:,.2f} (start 50,000)")

    def record_equity_day(self, ve):
        """8 Dec 2026: MRD trades are held overnight, so same-day round trips miss them (entry day and exit day each have
        one fill). The day P&L of the virtual account = today's close equity - the previous close equity (start 50,000)."""
        ec = self.ledger.setdefault("equity_close", {})
        prev = [v for d, v in sorted(ec.items()) if d < str(self.today)]
        base = prev[-1] if prev else float(self.ledger.get("start_equity") or self.cfg.get("virtual_equity") or ve)
        ec[str(self.today)] = round(ve, 2)
        self.ledger.setdefault("days", {})[str(self.today)] = round(ve - base, 2)
        self.ledger["realized"] = round(ve - float(self.ledger.get("start_equity") or base), 2)


STARTUP_TRIES = 3          # 13 Dec 2026 (run G): a transient Alpaca error at startup (clock/account/positions) used to kill
STARTUP_WAIT = (60, 180)   # the whole day (no hand-over -> no 15:50 decisions, due exits skipped). Retry startup only.


def run_with_retry(make, tries=STARTUP_TRIES, waits=STARTUP_WAIT, sleep=time.sleep):
    """Run Engine.run(); if it raises BEFORE the main loop started (e.started not set), build a fresh engine and try
    again (max `tries`, waits between). A crash inside the loop is re-raised at once (orders may be out). Pure (tested)."""
    for k in range(tries):
        e = make()
        try:
            return e, e.run()
        except Exception:
            log("CRASH", traceback.format_exc())
            if getattr(e, "started", False) or k == tries - 1:
                e.commit("bf_live crash log"); raise
            w = waits[min(k, len(waits) - 1)]
            log(f"startup failed (try {k + 1}/{tries}) -> retry in {w}s"); sleep(w)


def main():
    if not KEY or not SECRET: log("no keys"); sys.exit(1)
    cfg_text = open(CFG_PATH).read()
    e, r = run_with_retry(lambda: Engine(json.loads(cfg_text)))
    if r == "handover":
        open(os.path.join(ROOT, ".bf_handover"), "w").write(os.path.relpath(CFG_PATH, ROOT))


if __name__ == "__main__":
    main()
