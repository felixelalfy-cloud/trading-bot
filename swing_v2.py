"""
Swing v2 "Core + Boost"  -  PAPER TRADING ONLY
================================================
Runs once a day, about 30 min before the US close (GitHub Actions starts it).

Swing bot gets 50% of the account (the other 50% is the Claude bot). Two "families", 25% each:
    SPY family:  BIL (cash / T-bills)  |  SPY (1x)  |  SSO (2x)
    QQQ family:  BIL (cash / T-bills)  |  QQQ (1x)  |  QLD (2x)

Rules for each family (index = SPY or QQQ, today's price = live price ~15:30 NY):
    1. Index below its 200-day average           -> level 0: BIL (cash)
    2. Index above 200-day AND a boost signal     -> level 2: SSO / QLD (2x)
         boost signal = turn of month  (last trading day of the month,
                                        or 1st / 2nd trading day of the new month)
                     OR dip            (RSI(2) below 10; stays on until the
                                        price closes back above its 5-day average)
    3. Otherwise (above 200-day, no signal)       -> level 1: SPY / QQQ (1x)

Safety:
    - paper=True is hard-coded. This file can never trade real money.
    - Only touches the 6 symbols above. Anything else in the account is left alone.
    - Skips if the market is closed or the close is less than 5 min away.
    - DRY_RUN=true  -> only prints what it WOULD do, places no orders.
"""

import os
import sys
import time
import math
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pandas as pd
from alpaca.trading.client import TradingClient
from alpaca.trading.requests import MarketOrderRequest, GetCalendarRequest
from alpaca.trading.enums import OrderSide, TimeInForce
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest, StockLatestTradeRequest
from alpaca.data.timeframe import TimeFrame
from alpaca.data.enums import DataFeed, Adjustment

NY = ZoneInfo("America/New_York")

FAMILIES = {
    "SPY": {0: "BIL", 1: "SPY", 2: "SSO"},
    "QQQ": {0: "BIL", 1: "QQQ", 2: "QLD"},
}
SHARE_PER_FAMILY = 0.25     # each family gets 25% (swing bot = 50% of the account, Claude bot = the other 50%)
MIN_MINUTES_TO_CLOSE = 5
MAX_MINUTES_TO_CLOSE = 60   # only trade in the last hour
RSI_DIP_LEVEL = 10

DRY_RUN = os.environ.get("DRY_RUN", "false").strip().lower() == "true"
KEY = os.environ.get("ALPACA_KEY", "").strip()
SECRET = os.environ.get("ALPACA_SECRET", "").strip()


def log(msg=""):
    print(msg, flush=True)


def rsi(closes: pd.Series, period: int = 2) -> float:
    """Wilder RSI, last value."""
    delta = closes.diff()
    gain = delta.clip(lower=0).ewm(alpha=1 / period, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1 / period, adjust=False).mean()
    last_loss = loss.iloc[-1]
    if last_loss == 0:
        return 100.0
    rs = gain.iloc[-1] / last_loss
    return 100 - 100 / (1 + rs)


def is_turn_of_month(trading, today):
    """Last trading day of this month, or 1st/2nd trading day of this month."""
    start = today.replace(day=1)
    end = (start + timedelta(days=40)).replace(day=1) - timedelta(days=1)
    days = [c.date for c in trading.get_calendar(GetCalendarRequest(start=start, end=end))]
    days = [d if not isinstance(d, datetime) else d.date() for d in days]
    if today not in days:
        return False, "today is not a trading day"
    i = days.index(today)
    if i <= 1:
        return True, f"trading day #{i + 1} of the month"
    if i == len(days) - 1:
        return True, "last trading day of the month"
    return False, f"trading day #{i + 1} of {len(days)}"


def main():
    if not KEY or not SECRET:
        log("ERROR: ALPACA_KEY / ALPACA_SECRET are missing. Check GitHub > Settings > Secrets > Actions.")
        sys.exit(1)

    trading = TradingClient(KEY, SECRET, paper=True)   # PAPER ONLY
    data = StockHistoricalDataClient(KEY, SECRET)

    now_ny = datetime.now(NY)
    today = now_ny.date()
    log(f"=== Swing v2 Core+Boost | {now_ny:%Y-%m-%d %H:%M} New York | {'DRY RUN (no orders)' if DRY_RUN else 'LIVE PAPER'} ===")

    # ---- 1. Is the market open, and is there enough time left? ----
    clock = trading.get_clock()
    mins_left = (clock.next_close - clock.timestamp).total_seconds() / 60
    if not clock.is_open:
        log("Market is closed right now.")
        if not DRY_RUN:
            log("Nothing to do. Bye.")
            return
        log("(Dry run: calculating signals anyway with the latest prices.)")
    elif mins_left < MIN_MINUTES_TO_CLOSE:
        log(f"Only {mins_left:.0f} min to the close -> too late, skipping today.")
        return
    elif mins_left > MAX_MINUTES_TO_CLOSE and not DRY_RUN:
        log(f"{mins_left:.0f} min to the close -> too early (this is the other time-zone run). Skipping.")
        return
    else:
        log(f"Market open, {mins_left:.0f} min to the close.")

    # ---- 2. Prices: 400 days of daily closes + today's live price ----
    indices = list(FAMILIES.keys())
    bars = data.get_stock_bars(StockBarsRequest(
        symbol_or_symbols=indices,
        timeframe=TimeFrame.Day,
        start=now_ny - timedelta(days=420),
        feed=DataFeed.IEX,
        adjustment=Adjustment.ALL,
    )).df
    latest = data.get_stock_latest_trade(StockLatestTradeRequest(
        symbol_or_symbols=indices, feed=DataFeed.IEX))

    tom, tom_why = is_turn_of_month(trading, today)
    log(f"Turn of month: {'YES' if tom else 'no'} ({tom_why})")

    # current holdings
    positions = {p.symbol: p for p in trading.get_all_positions()}
    account = trading.get_account()
    equity = float(account.equity)
    log(f"Paper account equity: ${equity:,.2f} | cash: ${float(account.cash):,.2f}")
    log("")

    # ---- 3. Decide the target for each family ----
    plan = []
    for idx, levels in FAMILIES.items():
        df = bars.xs(idx, level="symbol")
        closes = df["close"].copy()
        closes.index = [ts.astimezone(NY).date() for ts in closes.index]
        closes = closes[closes.index < today]               # finished days only
        price = float(latest[idx].price)
        series = pd.concat([closes, pd.Series([price], index=[today])])

        sma200 = series.tail(200).mean()
        sma5 = series.tail(5).mean()
        r2 = rsi(series, 2)
        above = price > sma200
        holding_2x = levels[2] in positions

        dip_new = r2 < RSI_DIP_LEVEL
        dip_still_on = holding_2x and price <= sma5      # stay boosted until back above 5-day avg
        dip = above and (dip_new or dip_still_on)

        if not above:
            level, why = 0, "below 200-day average -> cash"
        elif tom or dip:
            reasons = []
            if tom:
                reasons.append("turn of month")
            if dip_new:
                reasons.append(f"dip (RSI2 {r2:.1f} < {RSI_DIP_LEVEL})")
            elif dip_still_on:
                reasons.append("dip still on (price not yet above 5-day avg)")
            level, why = 2, "boost: " + " + ".join(reasons)
        else:
            level, why = 1, "uptrend, no boost signal"

        target = levels[level]
        log(f"[{idx}] price {price:.2f} | 200d avg {sma200:.2f} | 5d avg {sma5:.2f} | RSI2 {r2:.1f}")
        log(f"[{idx}] -> level {level} = {target}  ({why})")
        plan.append((idx, levels, target))

    log("")

    # ---- 4. Trade: sell what is wrong, then buy what is missing ----
    family_symbols = {s for lv in FAMILIES.values() for s in lv.values()}
    targets = [t for _, _, t in plan]
    # how many families want each symbol (BIL can be wanted by both)
    want = {s: targets.count(s) for s in set(targets)}

    # sell symbols nobody wants anymore
    for sym in sorted(family_symbols):
        if sym in positions and sym not in want:
            log(f"SELL all {sym} ({positions[sym].qty} shares, ${float(positions[sym].market_value):,.2f})")
            if not DRY_RUN:
                trading.close_position(sym)

    if not DRY_RUN:
        time.sleep(5)   # let sells fill
        account = trading.get_account()
        positions = {p.symbol: p for p in trading.get_all_positions()}
        equity = float(account.equity)

    cash = float(account.cash)
    for sym, n in want.items():
        goal_value = equity * SHARE_PER_FAMILY * n
        have_value = float(positions[sym].market_value) if sym in positions else 0.0
        if have_value > 0.8 * goal_value:
            log(f"HOLD {sym} (have ${have_value:,.2f}, goal ${goal_value:,.2f})")
            continue
        to_buy = min(goal_value - have_value, cash * 0.99)
        if to_buy < 10:
            log(f"{sym}: not enough cash to buy (${cash:,.2f})")
            continue
        asset = trading.get_asset(sym)
        if asset.fractionable:
            req = MarketOrderRequest(symbol=sym, notional=round(to_buy, 2),
                                     side=OrderSide.BUY, time_in_force=TimeInForce.DAY)
            desc = f"${to_buy:,.2f}"
        else:
            px = float(data.get_stock_latest_trade(StockLatestTradeRequest(
                symbol_or_symbols=sym, feed=DataFeed.IEX))[sym].price)
            qty = math.floor(to_buy / px)
            if qty < 1:
                continue
            req = MarketOrderRequest(symbol=sym, qty=qty,
                                     side=OrderSide.BUY, time_in_force=TimeInForce.DAY)
            desc = f"{qty} shares"
        log(f"BUY {sym} {desc}")
        if not DRY_RUN:
            trading.submit_order(req)
            cash -= to_buy

    log("")
    log("Done." + ("  (DRY RUN: no orders were sent.)" if DRY_RUN else ""))


if __name__ == "__main__":
    main()
