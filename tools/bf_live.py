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

NY = ZoneInfo("America/New_York")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY = os.environ.get("ALPACA_KEY", "").strip(); SECRET = os.environ.get("ALPACA_SECRET", "").strip()
CFG_PATH = os.environ.get("BF_CONFIG", os.path.join(ROOT, "research/brute/live_today.json"))
MAX_MIN = float(os.environ.get("BF_MAX_MIN", "345"))       # GitHub job limit 360 min -> hand over before
DRY = os.environ.get("BF_DRY", "false").lower() == "true"
LEDGER = os.path.join(ROOT, "state/bf_ledger.json")
T0 = time.time()


def log(*a):
    s = f"{datetime.now(NY):%H:%M:%S} " + " ".join(str(x) for x in a)
    print(s, flush=True)
    try:
        d = os.path.join(ROOT, "logs/bf_live"); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, f"{datetime.now(NY):%Y-%m-%d}.log"), "a").write(s + "\n")
    except Exception:
        pass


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
        try:
            with open(LEDGER) as f:
                return json.load(f)
        except FileNotFoundError:
            return {"start_equity": self.cfg.get("virtual_equity"), "realized": 0.0, "days": {}, "open_daily": {}}

    def equity(self):
        """Virtual account: start 50,000 + (real paper equity now - real equity when the virtual account started).
        Works because nothing else trades this paper account (other bots disabled 7 Dec)."""
        acct = self.tc.get_account(); eq = float(acct.equity)
        if self.cfg.get("virtual_equity"):
            # 11 Dec 2026: new Alpaca paper account (new keys) -> start the virtual account fresh automatically
            aid = str(getattr(acct, "account_number", "") or getattr(acct, "id", ""))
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
                    if len(x): self.prev_close[s] = float(x.close.iloc[-1]); self.daily_close[s] = x.close.astype(float).values
                log("prev closes", len(self.prev_close), "via", feed); return
            except Exception as e:
                log("daily fetch failed", feed, e)

    def fetch_bars(self):
        from alpaca.data.requests import StockBarsRequest
        from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
        from alpaca.data.enums import DataFeed
        now = datetime.now(NY)
        start = datetime.combine(self.today, dtime(9, 30), NY)
        try:
            df = self.dc.get_stock_bars(StockBarsRequest(symbol_or_symbols=self.syms, timeframe=TimeFrame(5, TimeFrameUnit.Minute),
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

    def enter(self, st, sym, side, stop=None, target=None, exit_tm=None, daily=False, why=""):
        from alpaca.trading.requests import MarketOrderRequest, StopLossRequest, TakeProfitRequest
        from alpaca.trading.enums import OrderSide, TimeInForce, OrderClass
        key = (st["id"], sym)
        if key in self.done or sym in self.open or sym in self.ledger.get("pending_exits", {}): return
        if len(self.open) >= self.cfg.get("max_open", 40): log("max_open reached, skip", st["id"], sym); return
        px = self.price(sym)
        if not px: return
        notional = self.equity() * float(st.get("frac", self.cfg.get("frac", 0.1)))
        qty = int(notional // px)
        if qty < 1: return
        if stop is not None and (side == 1 and stop >= px or side == -1 and stop <= px): log("stop on wrong side, skip", st["id"], sym); return
        if target is not None and (side == 1 and target <= px or side == -1 and target >= px): target = None
        self.done.add(key)
        req = dict(symbol=sym, qty=qty, side=OrderSide.BUY if side == 1 else OrderSide.SELL, time_in_force=TimeInForce.DAY,
                   client_order_id=self.cid(st["id"], sym, "e"))
        if stop is not None or target is not None:
            if stop is None: stop = px * (1 - side * 0.05)                      # far safety stop if only a target
            if target is None: target = px * (1 + side * 0.25)                  # far dummy target (bracket needs both)
            req.update(order_class=OrderClass.BRACKET, stop_loss=StopLossRequest(stop_price=round(stop, 2)),
                       take_profit=TakeProfitRequest(limit_price=round(target, 2)))
        log(f"ENTER {st['id']} {sym} {'LONG' if side == 1 else 'SHORT'} {qty} @~{px:.2f} stop={stop and round(stop, 2)} tgt={target and round(target, 2)} exit={exit_tm} {why}")
        if DRY: self.open[sym] = dict(sid=st["id"], side=side, qty=qty, exit_tm=exit_tm, daily=daily); return
        try:
            self.tc.submit_order(MarketOrderRequest(**req))
            self.open[sym] = dict(sid=st["id"], side=side, qty=qty, exit_tm=exit_tm, daily=daily, t=time.time())
        except Exception as e:
            log("order failed", st["id"], sym, e)

    def close(self, sym, why):
        """Track an exit until Alpaca confirms the order is terminal and the position is flat."""
        if DRY:
            log("CLOSE(dry)", sym, why)
            self.finish_exit(sym)
            return
        pending = self.ledger.setdefault("pending_exits", {})
        if sym not in pending:
            position = self.open.get(sym, {})
            daily = self.ledger.get("open_daily", {}).get(sym, {})
            pending[sym] = {"sid": position.get("sid") or daily.get("sid") or "x", "why": why}
            if not self.checkpoint_exit():
                return
        self.reconcile_exit(sym)

    def finish_exit(self, sym):
        self.open.pop(sym, None)
        self.ledger.get("open_daily", {}).pop(sym, None)
        self.ledger.get("pending_exits", {}).pop(sym, None)

    def reconcile_exit(self, sym):
        from alpaca.common.exceptions import APIError
        from alpaca.trading.requests import MarketOrderRequest, GetOrdersRequest
        from alpaca.trading.enums import OrderSide, TimeInForce, QueryOrderStatus
        exit_state = self.ledger["pending_exits"][sym]
        sid = exit_state["sid"]
        self.done.add((sid, sym))
        try:
            order = None
            cid = exit_state.get("cid")
            if cid:
                try:
                    order = self.tc.get_order_by_client_id(cid)
                except APIError as e:
                    if e.status_code != 404:
                        raise

            # A successful position snapshot is authoritative. A failed request is not a flat position.
            qty = next((float(p.qty) for p in self.tc.get_all_positions() if p.symbol == sym), 0.0)
            if qty:
                position = self.open.setdefault(sym, {"sid": sid, "exit_tm": None,
                                                     "daily": sym in self.ledger.get("open_daily", {})})
                position.update(qty=abs(qty), side=1 if qty > 0 else -1)
            if order is not None:
                status = getattr(order.status, "value", order.status)
                observation = [status, abs(qty)]
                if exit_state.get("last_observation") != observation:
                    exit_state["last_observation"] = observation
                    log("EXIT status", sym, status, "remaining position", abs(qty), "client order", cid)
                if status not in {"filled", "canceled", "expired", "rejected"}:
                    return
                # The order endpoint can reflect a fill before the positions endpoint does.
                remaining = max(0, abs(exit_state["qty"]) - float(order.filled_qty or 0))
                if abs(qty) > remaining + 1e-8:
                    return
            working = self.tc.get_orders(GetOrdersRequest(status=QueryOrderStatus.OPEN, symbols=[sym], nested=True))
            if working:
                for existing in working:
                    if existing.client_order_id != cid:
                        self.tc.cancel_order_by_id(existing.id)
                return  # let cancellations settle before sizing another order
            if qty == 0:
                # If an uncertain submission is still missing, preserve its ID across polls.
                if cid and order is None:
                    return
                self.finish_exit(sym)
                self.save_ledger()
                log("EXIT confirmed flat", sym, exit_state["why"])
                return
            if cid and qty * exit_state["qty"] < 0:
                log("exit requires reconciliation: position reversed", sym)
                return
            if cid and order is None and qty != exit_state["qty"]:
                log("exit requires reconciliation: position changed while order is unconfirmed", sym)
                return

            if cid is None or order is not None:
                if cid:
                    self.n_orders = max(self.n_orders, int(cid.rsplit("-x", 1)[1]))
                cid = self.cid(sid, sym, "x")
                exit_state.update(cid=cid, qty=qty)
                exit_state.pop("last_observation", None)
            if not self.checkpoint_exit():
                return
            side = OrderSide.SELL if qty > 0 else OrderSide.BUY
            self.tc.submit_order(MarketOrderRequest(symbol=sym, qty=abs(qty), side=side,
                                                    time_in_force=TimeInForce.DAY, client_order_id=cid))
            log("EXIT submitted", sym, abs(qty), exit_state["why"])
        except Exception as e:
            log("exit pending", sym, e)

    def save_ledger(self):
        if DRY:
            return
        tmp = LEDGER + ".tmp"
        with open(tmp, "w") as f:
            json.dump(self.ledger, f, indent=1)
        os.replace(tmp, LEDGER)

    def checkpoint_exit(self):
        self.save_ledger()
        return os.environ.get("GITHUB_ACTIONS") != "true" or self.commit("bf_live exit checkpoint")

    # ------------------------------------------------------------ strategies (evaluated on completed 5-min bars)
    def run_strategy(self, st, nowm):
        k, p = st["kind"], st.get("p", {})
        if k == "xsec":
            return self.s_xsec(st, nowm, p)
        for sym in st["symbols"]:
            if (st["id"], sym) in self.done or sym in self.open or sym in self.ledger.get("pending_exits", {}): continue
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
            if sym in self.ledger.get("pending_exits", {}): continue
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
                self.close(sym, f"MRD exit: IBS {m['ibs']:.2f} RSI2 {m['rsi']:.0f} day {rec['days']}")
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
        return today == month_days[-pre], nxt[post - 1]

    def s_tom(self, st, sym, g, nowm, p):
        """Buy GLD at ~15:50 NY on the last trading day of the month, sell at ~15:50 on the 3rd trading day of the next month.
        Backtest 2016-2026 next to MRD (w=0.33): Sharpe 1.35 -> 1.47, max DD -19.3% -> -16.8%, train AND test better, corr ~0."""
        at = self.hm(p.get("at", "15:50"))
        if not (at <= nowm <= at + 6): return
        try: go, ex = self.tom_dates(self.today, self.trading_days(), int(p.get("pre", 1)), int(p.get("post", 3)))
        except Exception as e: log("TOM calendar failed", e); return
        log(f"TOM {sym}: last trading day of month={go} -> {'BUY, exit ' + str(ex) if go else 'no'}")
        if not go: self.done.add((st["id"], sym)); return
        st2 = dict(st); st2["frac"] = float(p.get("w", 0.33))
        self.enter(st2, sym, 1, exit_tm=None, daily=True, why="turn of month")
        if sym in self.open: self.ledger.setdefault("open_daily", {})[sym] = {"sid": st["id"], "since": str(self.today), "exit": str(ex)}
        self.done.add((st["id"], sym))

    def tom_exits(self, nowm):
        cfg_by = {s["id"]: s for s in self.cfg["strategies"]}
        for sym, rec in list(self.ledger.get("open_daily", {}).items()):
            if sym in self.ledger.get("pending_exits", {}): continue
            st = cfg_by.get(rec["sid"])
            if not st or st["kind"] != "tom" or rec.get("since") == str(self.today): continue
            at = self.hm(st.get("p", {}).get("at", "15:50"))
            if not (at <= nowm <= at + 6): continue
            if rec.get("exit") and str(self.today) >= rec["exit"]:
                if sym not in self.open: self.open[sym] = dict(sid=rec["sid"], side=1, qty=0, exit_tm=None, daily=True)
                self.close(sym, "TOM exit (day 3 of month)")
            self.done.add((rec["sid"], sym))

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
        for pos in self.tc.get_all_positions():
            s = pos.symbol
            sid = (self.ledger.get("pending_exits", {}).get(s, {}).get("sid")
                   or sid_of.get(s) or self.ledger.get("open_daily", {}).get(s, {}).get("sid"))
            if not sid: continue
            st = cfg_by.get(sid, {}); daily = st.get("kind") in ("ibs", "mrd", "tom")
            self.open[s] = dict(sid=sid, side=1 if float(pos.qty) > 0 else -1, qty=abs(float(pos.qty)),
                                exit_tm=None if daily else st.get("p", {}).get("exit", "15:50"), daily=daily)
        log("adopted open", self.open)

    def time_exits(self, nowm):
        pending = set(self.ledger.get("pending_exits", {}))
        for sym in pending:
            self.reconcile_exit(sym)
        for sym, o in list(self.open.items()):
            if sym in pending: continue
            if o.get("daily"):
                if {x["id"]: x["kind"] for x in self.cfg["strategies"]}.get(o["sid"]) in ("mrd", "tom"): continue
                since = self.ledger.get("open_daily", {}).get(sym, {}).get("since")
                if since and since != str(self.today) and nowm >= self.hm("15:50"):
                    self.close(sym, "daily exit (next day close)")
                continue
            if o.get("exit_tm") and nowm >= self.hm(o["exit_tm"]): self.close(sym, f"time exit {o['exit_tm']}")
        if nowm >= self.hm(self.cfg.get("flatten", "15:52")) and not getattr(self, "flattened", False):
            daily = set(self.ledger.get("open_daily", {}))
            for sym, o in list(self.open.items()):
                if sym not in self.ledger.get("pending_exits", {}) and not o.get("daily"):
                    self.close(sym, "end of day flatten")
            try:
                for pos in self.tc.get_all_positions():          # safety net: anything left that is not a daily hold
                    if (pos.symbol not in daily and pos.symbol not in self.ledger.get("pending_exits", {})
                            and not self.open.get(pos.symbol, {}).get("daily")):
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
            if sym in self.ledger.get("pending_exits", {}): continue
            if sym not in held and time.time() - self.open[sym].setdefault("t", time.time()) > 45:
                o = self.open.pop(sym); log("CLOSED by stop/target", sym, o["sid"])
        for sym in self.open: self.open[sym].setdefault("t", time.time())

    def commit(self, msg):
        if os.environ.get("GITHUB_ACTIONS") != "true" or DRY: return True
        try:
            self.save_ledger()
            subprocess.run("git add logs/bf_live state/bf_ledger.json && "
                           "(git diff --cached --quiet || git commit -qm \"%s\") && "
                           "for i in 1 2 3; do git pull -q --rebase && git push -q && exit 0; sleep 3; done; exit 1" % msg,
                           shell=True, cwd=ROOT, timeout=90, check=True)
            return True
        except Exception as e:
            log("commit failed", e)
            return False

    def run(self):
        clock = self.tc.get_clock()
        self.shift = close_shift(clock)
        if self.shift: log(f"EARLY CLOSE today: close-anchored times move {self.shift} min earlier (MRD at {self.hm('15:50') // 60}:{self.hm('15:50') % 60:02d})")
        log(f"=== bf_live {self.cfg['name']} | {len(self.cfg['strategies'])} strategies, {len(self.syms)} symbols | market open={clock.is_open} | equity used {self.equity():,.0f} ===")
        if self.cfg.get("liquidate_first") and os.environ.get("BF_FIRST", "false") == "true" and not DRY:
            self.tc.cancel_orders(); time.sleep(2)
            for pos in self.tc.get_all_positions():
                try: self.tc.close_position(pos.symbol); log("liquidated", pos.symbol, pos.qty)
                except Exception as e: log("liquidate failed", pos.symbol, e)
            self.cfg["liquidate_first"] = False
        self.fetch_daily(); self.adopt_open()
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
                    self.mrd_exits(nowm); self.tom_exits(nowm)
                    if nowm < self.hm(self.cfg.get("last_entry", "15:52")):
                        for st in self.cfg["strategies"]: self.run_strategy(st, nowm)
            self.sync_closed(); self.time_exits(nowm)
            if time.time() - last_commit > 600: self.commit(f"bf_live {now:%H:%M}"); last_commit = time.time()
            time.sleep(15)
        self.report(); self.commit("bf_live day report"); return "done"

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


def main():
    if not KEY or not SECRET: log("no keys"); sys.exit(1)
    cfg = json.load(open(CFG_PATH))
    e = Engine(cfg)
    try:
        r = e.run()
    except Exception:
        log("CRASH", traceback.format_exc()); e.commit("bf_live crash log"); raise
    if r == "handover":
        open(os.path.join(ROOT, ".bf_handover"), "w").write(os.path.relpath(CFG_PATH, ROOT))


if __name__ == "__main__":
    main()
