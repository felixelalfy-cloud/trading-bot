"""
Swing v3 "Vol core + IBS boost"  -  PAPER TRADING ONLY
=======================================================
Replaces swing_v2 (which tested at -0.6%/yr vs buy & hold). Runs in the last hour before the US close.

The swing bot gets 50% of the paper account ("sleeve"). 10 Nov 2026: split 50/50 into a QQQ part and a SPY part,
identical rules on each ETF's own data (and BIL for idle cash).
Target QQQ exposure, as a share of the sleeve:
    core  = min(1.0, 20% / QQQ's realized volatility of the last 20 days)    (calm market -> more, wild -> less)
    boost = +1.0 while an IBS trade is on:
              START: QQQ closes in the bottom 10% of its day range   (IBS = (close-low)/(high-low) < 0.1)
              END:   the first close above the previous day's high
    total = min(2.0, core + boost)        -> up to 2x the sleeve (= 1x the whole account), on margin
    8 Nov 2026: core = 0 while QQQ < 200-day average (trend filter).
    6 Nov 2026: X_swing gate (S>2 -> x0.5) + inverse leg (-0.5 short when stressed and in a downtrend), see code
    idle part of the sleeve (if total < 1) -> BIL (T-bills)
Trades at ~15:54 NY with market orders (a run that starts earlier waits). MOC is off: paper MOC filled only 27/137 on 3 Nov.
Only trades if the target changed by more than 15% of the sleeve, or the IBS boost switched on/off.

Backtest QQQ 1999-2026 (costs + T-bill rate + 1% margin cost): 26.0%/yr vs 10.6% buy & hold,
worst drop -66% vs -83%, ~40 trades/yr. Today's "close" is the live price ~15:15-15:55 NY (small error).

Safety: paper=True hard-coded. Only touches SPY, QQQ, SSO, QLD, BIL (it sells the old v2 holdings SSO/QLD).
DRY_RUN=true -> only prints.
"""
import os, sys, time, math
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
from alpaca.trading.client import TradingClient
from alpaca.trading.requests import MarketOrderRequest, StopOrderRequest, GetOrdersRequest
from alpaca.trading.enums import QueryOrderStatus
from alpaca.trading.enums import OrderSide, TimeInForce
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest, StockLatestTradeRequest
from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
from alpaca.data.enums import DataFeed, Adjustment

NY = ZoneInfo("America/New_York")
BOOST_VETO = 0.35   # 23 Nov 2026, see the event block
SLEEVE = 0.70   # 23 Nov 2026 (Felix: free choice): swing 70% / Claude 30%. Swing has 23y backtest (Sharpe 1.1); Claude bot unproven live (-$936 in 4 weeks).
VOL_TARGET = 0.20
IBS_ENTRY = 0.10
MAX_TOTAL = 2.0
BAND = 0.15
OLD = ["SSO", "QLD"]                  # swing v2 leftovers, always sold
# 10 Nov 2026: two sleeves, 50% QQQ + 50% SPY, same rules each (research/worker/path5.py, QQQ+SPY 2000-2026, MA200 version,
# costs incl.: CAGR 22.7% -> 20.3%, Sharpe 0.91 -> 0.97, max drop -42% -> -32%; Sharpe better in both halves).
SYMS = ["QQQ", "SPY"]
SPLIT = {"QQQ": 0.5, "SPY": 0.5}
EXEC_LEFT = float(os.environ.get("EXEC_LEFT", "").strip() or 6)   # trade when 6 min are left (~15:54 NY); backup runs use 3 (bot.yml)
WAIT_MAX = float(os.environ.get("WAIT_MAX", "").strip() or 50)     # 1 Dec 2026: env override (chained runs use 65). A run that starts up to 50 min before that waits for it (GitHub starts runs ~25-30 min late)
MIN_LEFT = 1      # a late run still trades if >= 1 min is left
DRY_RUN = os.environ.get("DRY_RUN", "false").strip().lower() == "true"
# 26 Nov 2026 kill switch (same as claude_bot.py): KILL file in the repo root or repo variable BOT_KILL=1
# -> the swing bot sends NO orders (runs as a dry run). Holdings are kept, not sold. Delete KILL to resume.
KILL = (str(os.environ.get("BOT_KILL", "")).strip().lower() in ("1", "true", "yes", "on")
        or os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "KILL")))
if KILL:
    DRY_RUN = True
KEY = os.environ.get("ALPACA_KEY", "").strip(); SECRET = os.environ.get("ALPACA_SECRET", "").strip()


def log(m=""): print(m, flush=True)


# 19 Nov 2026: two scheduled runs from different cron queues traded at the same second (18 Nov 15:54 NY). Both passed the
# "orders still waiting" check; one closed the QQQ short, the other crashed on close_position (qty held by the first).
# A buy could have been doubled the same way. Fix: every order gets a fixed client_order_id per day + symbol + step.
# Alpaca rejects a second order with the same id, so a twin run stops cleanly instead of trading twice.
def order_id(day, sym, tag):
    return f"swing-{day:%Y%m%d}-{sym}-{tag}"


def is_twin_error(e):
    """True if the broker refused because another run already sent this order / holds these shares."""
    t = str(e).lower()
    return ("client_order_id" in t) or ("duplicate" in t) or ("insufficient qty" in t) or ("held_for_orders" in t)


def already_traded(orders, day):
    """Client ids of today's swing orders that (partly) filled. Non-empty -> an earlier run already traded today."""
    pre = f"swing-{day:%Y%m%d}-"
    return [o.client_order_id for o in orders
            if str(getattr(o, "client_order_id", "") or "").startswith(pre) and float(getattr(o, "filled_qty", 0) or 0) > 0]


def send(tc, day, sym, qty, side, tag, tif):
    """Submit one market order with a fixed id. Returns the order, or None if a twin run already sent it."""
    try:
        return tc.submit_order(MarketOrderRequest(symbol=sym, qty=qty, side=side, time_in_force=tif,
                                                  client_order_id=order_id(day, sym, tag)))
    except Exception as e:
        if is_twin_error(e):
            log(f"{sym} {tag}: broker refused ({str(e)[:120]}) -> another run already traded today. Stop.")
            return None
        raise


def ibs_state(df):
    """Walk the last ~40 days: is an IBS trade on after the last row? df has high/low/close (last row = today)."""
    on = False; start = None
    h, l, c = df["high"].values, df["low"].values, df["close"].values
    for i in range(1, len(df)):
        if on and c[i] > h[i - 1]:
            on = False
        elif not on and h[i] > l[i] and (c[i] - l[i]) / (h[i] - l[i]) < IBS_ENTRY:
            on = True; start = df.index[i]
    return on, start


def main():
    if not KEY or not SECRET:
        log("ERROR: ALPACA_KEY / ALPACA_SECRET missing."); sys.exit(1)
    tc = TradingClient(KEY, SECRET, paper=True)
    data = StockHistoricalDataClient(KEY, SECRET)
    now = datetime.now(NY); today = now.date()
    log(f"=== Swing v3 Vol core + IBS boost | {now:%Y-%m-%d %H:%M} NY | {'DRY RUN' if DRY_RUN else 'LIVE PAPER'} ===")
    if KILL:
        log("KILL SWITCH on -> no orders this run (holdings unchanged). Delete the KILL file to resume.")

    clock = tc.get_clock(); mins_left = (clock.next_close - clock.timestamp).total_seconds() / 60
    if not clock.is_open and not DRY_RUN:
        log("Market closed. Bye."); return
    if clock.is_open and mins_left < MIN_LEFT:
        log(f"Only {mins_left:.1f} min left -> skip."); return
    if clock.is_open and mins_left > EXEC_LEFT and not DRY_RUN:
        # Test 4 Nov 2026 (QQQ 1h, 722 days): IBS traded at 15:30 made +8.0%/yr vs +14.9%/yr at the close.
        # So wait inside this run until ~15:54 NY instead of trading whenever GitHub happens to start us.
        wait = mins_left - EXEC_LEFT
        if wait > WAIT_MAX:
            log(f"{mins_left:.0f} min to the close -> too early, skip."); return
        log(f"{mins_left:.0f} min to the close -> waiting {wait:.0f} min, trading at ~{EXEC_LEFT} min before the close.")
        time.sleep(wait * 60)
        now = datetime.now(NY)
        clock = tc.get_clock(); mins_left = (clock.next_close - clock.timestamp).total_seconds() / 60
        if not clock.is_open:
            log("Market closed while waiting?! Bye."); return

    # already sent today's orders (e.g. market-on-close still waiting)? then do nothing.
    # 10 Nov 2026 fix: ignore STOP orders here. A leftover GTC protective stop (stops are off since 8 Nov) made every
    # run since 9 Nov exit at this line, so the 9 Nov trade (MA200 filter) never happened. Stops are cancelled below.
    waiting = [o for o in tc.get_orders() if o.symbol in SYMS + ["BIL"] and "stop" not in str(getattr(o, "type", None) or o.order_type).lower()]
    if waiting and not DRY_RUN:
        log(f"{len(waiting)} {'/'.join(SYMS)}/BIL order(s) still waiting (sent by an earlier run today) -> nothing to do."); return
    # 25 Nov 2026 fix: ONE trading run per day. 24 Nov: run A (15:54 NY) covered the QQQ/SPY shorts (S=1.49), run B was
    # refused (same 'flip' id), but backup run C (15:57, S=1.59) used new ids ('sell') and re-shorted 14 QQQ + 12 SPY.
    # Fixed ids only stop identical orders; any filled swing order with today's id prefix now ends the run.
    if not DRY_RUN:
        done = already_traded(tc.get_orders(GetOrdersRequest(status=QueryOrderStatus.CLOSED, after=datetime.combine(today, datetime.min.time(), NY), limit=200)), today)
        if done:
            log(f"Already traded today ({', '.join(done[:4])}) -> one trading run per day, nothing to do."); return
    # 3 Nov 2026: Alpaca paper filled a 137-share MOC order only 27 shares, then expired it.
    # Plain DAY market orders fill fully and immediately in paper, so MOC is off.
    use_moc = False
    log(f"{mins_left:.0f} min to the close -> {'market-on-close orders (fill at the official close)' if use_moc else 'market orders'}")

    # ---- per-ETF signal (identical rules for QQQ and SPY, each on its own data) --------------------------------
    sig = {}
    for sym in SYMS:
        d = data.get_stock_bars(StockBarsRequest(symbol_or_symbols=sym, timeframe=TimeFrame.Day,
                                                 start=now - timedelta(days=330), feed=DataFeed.IEX,
                                                 adjustment=Adjustment.ALL)).df.xs(sym, level="symbol")
        d.index = [ts.astimezone(NY).date() for ts in d.index]
        d = d[d.index < today][["high", "low", "close"]]
        price = float(data.get_stock_latest_trade(StockLatestTradeRequest(symbol_or_symbols=sym, feed=DataFeed.IEX))[sym].price)
        try:
            m = data.get_stock_bars(StockBarsRequest(symbol_or_symbols=sym, timeframe=TimeFrame(5, TimeFrameUnit.Minute),
                                                     start=datetime(today.year, today.month, today.day, 9, 30, tzinfo=NY),
                                                     feed=DataFeed.IEX)).df.xs(sym, level="symbol")
            hi, lo = max(float(m["high"].max()), price), min(float(m["low"].min()), price)
        except Exception as e:
            log(f"({sym}: no intraday bars: {e}; using live price only)"); hi = lo = price
        if clock.is_open or DRY_RUN:
            d.loc[today] = [hi, lo, price]
        rets = d["close"].pct_change().dropna().tail(20)
        vol = float(rets.std() * np.sqrt(252))
        core = min(1.0, VOL_TARGET / vol) if vol > 0 else 1.0
        # 8 Nov 2026: TREND FILTER on the core: below its 200-day average (incl. today's live price) -> core = 0
        # (IBS boost still runs). Backtest QQQ 2000-2026: Sharpe 0.82 -> 0.92, max drop -67% -> -42%. research/swing_trend_filter.py
        ma200 = float(d["close"].tail(200).mean()) if len(d) >= 200 else None
        if ma200 is not None and price < ma200:
            log(f"TREND FILTER: {sym} {price:.2f} below 200-day avg {ma200:.2f} -> core {core:.2f} -> 0 (IBS boost unaffected)")
            core = 0.0
        on, since = ibs_state(d.tail(45))
        on_yday, _ = ibs_state(d.iloc[:-1].tail(45)) if len(d) > 2 else (on, None)
        ibs_today = (price - lo) / (hi - lo) if hi > lo else 0.5
        total = min(MAX_TOTAL, core + (1.0 if on else 0.0))
        below20 = price < float(d["close"].tail(20).mean())
        log(f"{sym} {price:.2f} | day H/L {hi:.2f}/{lo:.2f} | IBS today {ibs_today:.2f} | 20d vol {vol*100:.1f}% -> core {core:.2f}"
            f" | IBS boost {'ON since ' + str(since) if on else 'off'} -> {total:.2f}x")
        sig[sym] = dict(price=price, total=total, switched=(on != on_yday), below20=below20, boost=on, core=core)

    # ---- 6 Nov 2026: swing-only risk variable X_swing + inverse (short) leg -------------------------------
    # S = stress at the close = mean of z-scores (last 252 days) of: VXN level, chips weaker than QQQ over
    # 3 days (SMH vs QQQ), |QQQ return today|.  One market-stress number, applied to BOTH ETFs.
    #   X_swing gate : S > 2.0  -> exposure x 0.5
    #   inverse leg  : S > 1.5 and the ETF below its 20-day average and exposure < 1 -> -0.5 (short, half its sleeve)
    # Backtest 2002-2026 (QQQ, picked on 2002-13): Sharpe 0.87->0.89 (2002-13), 1.23->1.34 (2014-24), 0.71->0.81 (last 2y).
    S_sw, s_parts = None, {}
    try:
        def zl(x):
            x = x.dropna(); w = x.iloc[-252:]
            return float((x.iloc[-1] - w.mean()) / w.std()) if len(w) > 60 and w.std() > 0 else 0.0
        bars = data.get_stock_bars(StockBarsRequest(symbol_or_symbols=["QQQ", "SMH"], timeframe=TimeFrame.Day,
                                                    start=now - timedelta(days=420), feed=DataFeed.IEX,
                                                    adjustment=Adjustment.ALL)).df
        cq = bars.xs("QQQ", level="symbol")["close"]; cs = bars.xs("SMH", level="symbol")["close"]
        cq.index = [t.astimezone(NY).date() for t in cq.index]; cs.index = [t.astimezone(NY).date() for t in cs.index]
        cq = cq[cq.index < today]; cs = cs[cs.index < today]
        ps = float(data.get_stock_latest_trade(StockLatestTradeRequest(symbol_or_symbols="SMH", feed=DataFeed.IEX))["SMH"].price)
        cq.loc[today] = sig["QQQ"]["price"]; cs.loc[today] = ps
        rq = cq.pct_change(); rel3 = (cs.pct_change() - rq).rolling(3).sum()
        s_parts["semi_rel"] = zl(-rel3); s_parts["abs_ret"] = zl(rq.abs())
        try:
            import yfinance as yf
            vx = yf.download("^VXN", period="2y", interval="1d", progress=False, auto_adjust=True)["Close"].squeeze()
            s_parts["vxn"] = zl(vx)
        except Exception as e:
            log(f"(VXN not available: {e}; S uses 2 parts)")
        S_sw = float(np.mean(list(s_parts.values())))
    except Exception as e:
        log(f"(X_swing not computed: {e}; plain swing v3)")
    # ---- 6 Nov 2026 (Felix): EVENT RISK from Claude's news judgment (ideas/risk_x.json, set by the market watch,
    # incl. Polymarket/Kalshi odds). exposure x (1 - event_risk); swing_inverse -> SHORT 0.5 sleeve.
    # Judgment-based: can't be backtested, it is logged in logs/risk_x_log.csv and judged forward.
    ev, ev_inv, ev_note, ev_dir = 0.0, False, "", "down"
    try:
        import json as _j
        rx = _j.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ideas", "risk_x.json")))
        if rx.get("date") == str(today):
            ev = min(1.0, max(0.0, float(rx.get("event_risk", 0.0)))); ev_inv = bool(rx.get("swing_inverse")); ev_note = rx.get("event_note", ""); ev_dir = str(rx.get("event_dir", "down"))
    except Exception:
        pass
    if S_sw is not None:
        x_gate = 0.5 if S_sw > 2.0 else 1.0
        log(f"X_swing: S={S_sw:.2f} ({', '.join(f'{k} {v:+.2f}' for k, v in s_parts.items())}) -> gate x{x_gate}")
        for sym in SYMS:
            t = sig[sym]["total"] * x_gate
            # 23 Nov 2026: no inverse leg while the IBS boost is on (20 Nov: boost 1x x gate 0.5 - inverse 0.5 = 0 -> sold
            # everything at the Friday low, missed +6.7% on Monday). Backtest 2003-2026 (/tmp/swbt.py, journal): CAGR 26.3->26.8%,
            # Sharpe 1.15->1.16, maxDD -29->-27%; better in 2003-13 and 2014-26.
            inv = -0.5 if (S_sw > 1.5 and sig[sym]["below20"] and t < 1.0 and not sig[sym]["boost"]) else 0.0
            if inv: log(f"{sym}: INVERSE LEG -0.5 (stressed + below 20-day avg)")
            sig[sym]["total"] = max(-1.0, min(MAX_TOTAL, t + inv))
    # 23 Nov 2026: NO DIP-BUY INTO A CALLED SELL-OFF. The IBS boost buys +1x after a close at the day's low. On 19 Nov it bought
    # ~$30k QQQ/SPY while Claude's event call was 'down 0.35'; QQQ fell -5.7% next day (~-$1.5k). Rule: event_risk >= 0.35 with
    # direction down -> no NEW boost and an open boost is dropped (core stays). Not backtestable (judgment input); the event
    # call was right 9 of 11 days (logs/regime_score, journal). Forward-tracked in the swing log.
    # 1 Dec 2026 (Felix: "it's obviously not working, change it"): the judgment overlay below is now OFF by default.
    # Evidence: logs/swing_audit.md since 3 Nov -> live -$1,918 vs the tested rules alone +$811 (gap -$2,729), worst on
    # 4 Nov (-1,208) and 23 Nov (-1,966), both overlay days. The rules (vol core + IBS + X_swing + inverse leg) are backtested
    # 2002-2026; the overlay is not. It still runs as a SHADOW: the log says what it would have done, so it can be re-judged.
    # Turn back on with repo variable / env SWING_EVENT_OVERLAY=on.
    overlay_on = os.environ.get("SWING_EVENT_OVERLAY", "off").strip().lower() == "on"
    if not overlay_on and ev > 0:
        log(f"EVENT OVERLAY OFF (shadow): event_risk {ev:.2f} {ev_dir}{' inverse' if ev_inv else ''} ({ev_note}) would have changed exposure; ignored")
        ev, ev_inv = 0.0, False
    if ev >= BOOST_VETO and ev_dir == "down":
        for sym in SYMS:
            if sig[sym]["boost"]:
                # 23 Nov evening: veto record is 1-1 (right 19 Nov, wrong 20 Nov: +6.7% rebound) and capitulation closes are the
                # best IBS trades in history (QQQ IBS<0.1 & day<-3% since 2010: next day +0.93%, n=31) -> only HALVE the boost.
                sig[sym]["total"] = max(-1.0, sig[sym]["total"] - 0.5 * (0.5 if (S_sw is not None and S_sw > 2.0) else 1.0))
                log(f"{sym}: IBS boost VETOED (event_risk {ev:.2f} down) -> {sig[sym]['total']:.2f}x")
    if ev > 0:
        for sym in SYMS:
            sig[sym]["total"] = -0.5 if ev_inv else sig[sym]["total"] * (1 - ev)
        log(f"EVENT RISK {ev:.2f} ({ev_note}) -> exposure x{1-ev:.2f}{' -> INVERSE: short 0.5 of each sleeve' if ev_inv else ''}")

    acct = tc.get_account(); equity = float(acct.equity); sleeve = equity * SLEEVE
    pos = {p.symbol: p for p in tc.get_all_positions()}
    have_b = float(pos["BIL"].market_value) if "BIL" in pos else 0.0
    log(f"Equity ${equity:,.0f} | swing sleeve ${sleeve:,.0f} = " + " + ".join(f"{SPLIT[s]:.0%} {s}" for s in SYMS) + f" | BIL ${have_b:,.0f}")

    # 6 Nov 2026: protective stop; 8 Nov 2026: OFF (retest: CAGR 23.1% -> 19.2%, Sharpe 0.92 -> 0.81, max drop -42% -> -50%).
    # Old stops are still cancelled here, so no stale stop stays open.
    STOP_PCT = None
    if not DRY_RUN:
        for o in tc.get_orders(GetOrdersRequest(status=QueryOrderStatus.OPEN, symbols=SYMS)):
            if "stop" in str(getattr(o, "type", None) or o.order_type).lower():
                try:
                    tc.cancel_order_by_id(o.id); log(f"Cancelled old {o.symbol} protective stop @ {o.stop_price}")
                except Exception as e:
                    log(f"(cancel stop failed: {e})")
        time.sleep(2)

    # 1) always sell swing v2 leftovers
    for s in OLD:
        if s in pos:
            log(f"SELL all {s} (old v2 holding, ${float(pos[s].market_value):,.0f})")
            if not DRY_RUN: tc.close_position(s)
    if not DRY_RUN and any(s in pos for s in OLD):
        time.sleep(5); acct = tc.get_account()

    # 2) each ETF on its own part of the sleeve. Sells first, so buys can use the freed buying power.
    plan = []
    bil_goal = 0.0
    for sym in SYMS:
        sub = sleeve * SPLIT[sym]; g = sig[sym]
        have = float(pos[sym].market_value) if sym in pos else 0.0
        cur = have / sub if sub else 0
        bil_goal += max(0.0, 1 - max(g["total"], 0.0)) * sub
        log(f"{sym}: now ${have:,.0f} ({cur:.2f}x of ${sub:,.0f}) -> target {g['total']:.2f}x")
        if abs(g["total"] - cur) <= BAND and not g["switched"]:
            log(f"{sym} HOLD: change {g['total'] - cur:+.2f}x is inside the {BAND:.2f} band, no boost switch.")
            continue
        plan.append((sym, g["total"] * sub, have, g["price"]))
    plan.sort(key=lambda r: r[1] - r[2])   # biggest sells first
    for sym, goal, have, price in plan:
        if (goal < 0 < have) or (have < 0 <= goal):   # long <-> short: close first, then open the rest
            log(f"Flip {sym} {'long -> short' if goal < 0 else 'short -> long'}: closing ${have:,.0f} first")
            if not DRY_RUN:
                cq = abs(int(float(pos[sym].qty)))
                if send(tc, today, sym, cq, OrderSide.BUY if have < 0 else OrderSide.SELL, "flip", TimeInForce.DAY) is None:
                    return
                time.sleep(5)
            have = 0.0
        diff = goal - have
        side = OrderSide.BUY if diff > 0 else OrderSide.SELL
        qty = math.floor(abs(diff) / price)
        if side == OrderSide.BUY:
            if not DRY_RUN: acct = tc.get_account()
            bp = float(acct.buying_power) * 0.95
            if qty * price > bp:
                log(f"Buying power ${bp:,.0f} is less than the planned buy -> capped.")
                qty = math.floor(bp / price)
        if qty >= 1:
            log(f"{side.value.upper()} {qty} {sym} (~${qty*price:,.0f}) -> target ${goal:,.0f}")
            if not DRY_RUN:
                o = send(tc, today, sym, qty, side, side.value, TimeInForce.CLS if use_moc else TimeInForce.DAY)
                if o is None:
                    return
                for _ in range(12):   # check the fill (paper market orders normally fill in seconds)
                    time.sleep(5); o = tc.get_order_by_id(o.id)
                    if str(o.status).lower().endswith(("filled", "canceled", "expired", "rejected")) and "partially" not in str(o.status).lower(): break
                log(f"{sym} order: {o.status} | filled {o.filled_qty}/{o.qty} @ {o.filled_avg_price}")
    # 3) BIL for the idle part of the sleeve (only adjust if >10% of sleeve off)
    if abs(bil_goal - have_b) > 0.10 * sleeve:
        bpx = float(data.get_stock_latest_trade(StockLatestTradeRequest(symbol_or_symbols="BIL", feed=DataFeed.IEX))["BIL"].price)
        q = math.floor(abs(bil_goal - have_b) / bpx)
        if q >= 1:
            sd = OrderSide.BUY if bil_goal > have_b else OrderSide.SELL
            log(f"{sd.value.upper()} {q} BIL -> idle-cash target ${bil_goal:,.0f}")
            if not DRY_RUN:
                time.sleep(3)
                if send(tc, today, "BIL", q, sd, sd.value, TimeInForce.CLS if use_moc else TimeInForce.DAY) is None:
                    return
    log("Done." + ("  (DRY RUN: no orders sent)" if DRY_RUN else ""))


if __name__ == "__main__":
    main()
