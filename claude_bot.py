"""
Claude bot  -  PAPER TRADING ONLY
==================================
Executes the trade ideas Claude writes into ideas/ideas.json (hourly market watch),
and manages the open trades. Runs on GitHub Actions:
  - right after Claude pushes a new ideas.json
  - every 15 min during US market hours (to manage trades, close at end of day)

It gets 50% of the paper account. The other 50% belongs to the swing bot (swing_v3.py).

ideas/ideas.json format:
{
  "written_at": "2026-10-29T10:40:00-04:00",
  "ideas": [
    {"id": "nvda1", "symbol": "NVDA", "side": "sell",          # buy = long, sell = short
     "entry_type": "limit",                                    # market | limit | stop
     "entry_price": 105.0,                                     # not needed for market
     "stop": 106.0, "target": 100.0,
     "risk_usd": 400,                                          # Claude picks this per trade
     "valid_until": "15:00",                                   # NY time, unfilled entry is cancelled after
     "reason": "fade at resistance, weak market"}
  ],
  "cancel": ["amd2"]                                           # ids of today's unfilled entries to cancel
}

SEATBELT (hard limits, cannot be changed by ideas.json):
  - never trades the swing bot's symbols
  - max $2,000 risk per trade (risk_usd x X, see below)
  - max $10,000 risk in all open Claude trades together
  - Claude positions together never bigger than 50% of the account
  - day loss of -$1,500 -> cancel everything, close everything, no new trades today
  - NO REVENGE TRADING: after 2 losing trades in a day -> no new entries today
  - risk multiplier X (ideas/risk_x.json, written by the market watch with tools/risk_x.py):
    the bot trades risk_usd x X  (X 0.25 stressed .. 1.5 calm; stale/missing -> 0.75)
  - 10-day goal: +5% of the sleeve per 10 trading days (shown in the status; missing it = a failed block.
    Never size up to catch up: the risk rules above don't change when behind)
  - no new entries after 15:15 NY, everything closed from 15:35 NY (no overnight trades)
  - every position always has a stop
  - KILL SWITCH (26 Nov 2026): a file named KILL in the repo root (or repo variable BOT_KILL=1)
    -> cancel all Claude orders, close all Claude positions, no new entries until it is removed.
    Phone: GitHub app/website -> repo -> Add file -> name it KILL -> commit. Delete the file to resume.
    AUTO: the same happens by itself if the last 10 finished trading days lost more than $2,000
    (switches itself off again when those days drop out of the 10-day window).
  - TREND-A is shadow-only since 26 Nov 2026 (PLAN_LIVE = False): logged, not traded.
  - MOVER rule (27 Nov 2026, tools/mover_scan.py): the bot scans ~155 stocks itself at 9:55/10:55/11:55/12:55 NY
    (4%+ movers on 2x volume, with the move, stop beyond VWAP), 0.4% of equity risk each, max 6/day.
  - intraday gross limit 1.0x equity (was the 30% sleeve), one trade <= 25% of equity; daily loss stop -$1,500
  - STALE PRICE GUARD (26 Nov 2026): no new entry if the latest trade print is older than
    STALE_MAX_MIN minutes (a stale quote must never size or trigger a trade)
  - REGIME (16 Nov 2026, ideas/regime.json, written by Claude's event check with tools/regime.py):
    the agent reads news + calendar before the open and can make the bot SAFER only:
    size_mult 0..1 on every trade (also TREND-A), plan_ok false = TREND-A not traded today,
    flatten true = close everything now and stand aside. Missing/old file -> normal day.
    It can never raise a limit above. Scored every evening: tools/regime_score.py -> logs/regime_score.md
"""

import os, sys, json, math, re, time
from datetime import datetime, timedelta, time as dtime
from zoneinfo import ZoneInfo

from alpaca.trading.client import TradingClient
from alpaca.trading.requests import (ReplaceOrderRequest, MarketOrderRequest, LimitOrderRequest, StopOrderRequest,
                                     GetOrdersRequest, TakeProfitRequest, StopLossRequest)
from alpaca.trading.enums import OrderSide, TimeInForce, OrderClass, QueryOrderStatus
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockLatestTradeRequest, StockBarsRequest
from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
from alpaca.data.enums import DataFeed
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools"))
import mover_scan   # 27 Nov 2026: in-code MOVER rule (see tools/mover_scan.py)

NY = ZoneInfo("America/New_York")
SWING_SYMBOLS = {"SPY", "QQQ", "SSO", "QLD", "BIL"}

SLEEVE_SHARE = 0.30   # 23 Nov 2026: see swing_v3.py SLEEVE (70/30). Claude trades are sized by $ risk, so this only caps exposure.
MAX_RISK_PER_TRADE = 2000     # 6 Nov 2026: doubled (Felix), scaled by X
MAX_OPEN_RISK = 10000
DAILY_LOSS_STOP = -1500        # 27 Nov 2026: -500 -> -1500 (1.5% of the account): MOVER risks 0.4%/trade, -500 stopped it after 1 loser
_OLD_DAILY_STOP = -500        # 17 Nov 2026: was -1500, never triggered before a single trade lost $750
BRAKE_DAYS, BRAKE_LOSS, BRAKE_MULT = 5, -500, 0.5   # 17 Nov 2026: last 5 days <= -$500 -> every trade x0.5
# 18 Nov 2026: mirror of the brake = size up slowly ONLY after a proven winning stretch (never 5x on one good day):
# last 20 days >= +$1,000 and last 5 days > 0 -> x1.25; last 20 days >= +$2,500 and last 5 days > 0 -> x1.5. Never above x1.5.
BOOST_DAYS, BOOST_STEPS = 20, ((2500, 1.5), (1000, 1.25))


def size_mult_from_history(past):
    """past = finished daily P&L values, oldest first. Returns (mult, reason)."""
    last5, last20 = sum(past[-BRAKE_DAYS:]), sum(past[-BOOST_DAYS:])
    if last5 <= BRAKE_LOSS:
        return BRAKE_MULT, f"BRAKE: last {len(past[-BRAKE_DAYS:])} days {last5:,.0f} <= {BRAKE_LOSS} -> all risk x{BRAKE_MULT}"
    if last5 > 0:
        for lvl, m in BOOST_STEPS:
            if last20 >= lvl:
                return m, f"BOOST: last 20 days +{last20:,.0f} >= {lvl} and last 5 days +{last5:,.0f} -> all risk x{m}"
    return 1.0, ""
# 19 Nov 2026: per-setup sizing from data (research/improve1119). Relative-weakness shorts ([weak_S]/[rs], the most traded
# setup) have no edge: 2y hourly -0.04..-0.06R in both halves at every time of day; last 60d 5-min +0.02R overall and
# -0.07R after 14:30 in all three thirds; live 15 trades -0.39R. -> half size, and no new entries after 13:00 NY.
# News-thesis trades ([news], [newsreact], [felix]) keep full size (live: 5 filled, +4.6R). Everything else unchanged.
TAG_RULES = {"weak_s": (0.5, dtime(13, 0)), "rs": (0.5, dtime(13, 0))}
# 1 Dec 2026: relative-weakness shorts OFF (rejected, so they land in the shadow log and keep being scored). Evidence: 2-yr hourly
# backtest negative in all three thirds (-0.062/-0.044/-0.052R), late entries negative in every third, live 13 weak_S -0.39R
# (-$492 planned) while news-thesis tags are +6.5R. Standard practice (cut setups whose out-of-sample expectancy is < 0).
# Back on only if the shadow score turns positive over 20+ ideas. Set env TAG_OFF="" to undo.
TAG_OFF = {t.strip().lower() for t in os.environ.get("TAG_OFF", "weak_s,rs").split(",") if t.strip()}


def tag_policy(reason, now_t):
    """reason = idea reason text ('[rs] ...'); now_t = datetime.time in NY. Returns (size_mult, reject_reason or None)."""
    m = re.match(r"\s*\[([A-Za-z_]+)\]", str(reason or ""))
    tag = m.group(1).lower() if m else ""
    if tag in TAG_OFF:
        return 0.0, f"[{tag}] setup switched off 1 Dec 2026 (negative out-of-sample: 2-yr -0.05R, live -0.39R); shadow only"
    if tag in TAG_RULES:
        mult, last = TAG_RULES[tag]
        if now_t >= last:
            return 0.0, f"[{tag}] setup: no new entries after {last.strftime('%H:%M')} NY (late relative-weakness shorts lose: -0.07R)"
        return mult, None
    return 1.0, None


# 21 Nov 2026: WITH-THE-MOVE rule. Problem: X, the losing-streak brake and the regime all shrink size on stress days, and
# they shrink BOTH directions. On 20 Nov (Nasdaq-100 -4.5%) the bot was short MU/AMD with the rout, right all day, but
# $200 x X 0.25 x brake 0.5 = $25 risk = 1 share -> +$76. Losers on normal days ran at full size -> big red days, tiny green days.
# X predicts move SIZE, not direction, and a wide stop already cuts the share count (qty = risk / stop distance),
# so for news-thesis trades WITH the agent's event direction we floor X at 0.75 and skip the brake.
# Live evidence: [news]/[newsreact] filled trades +4.6R (to 19 Nov) + MU +2.5R / AMD +0.4R on 20 Nov; event_dir right 9/11.
# Hard limits unchanged ($2,000/trade, -$500 day stop, 2 losers/day, regime can still veto).
WITH_MOVE_TAGS = {"news", "newsreact", "felix"}
WITH_MOVE_MIN_EVENT, WITH_MOVE_X_FLOOR = 0.40, 0.75


def with_move(reason, side, event_risk, event_dir):
    """True if a news-thesis trade goes the same way as the agent's event call (e.g. short on a 'down' day)."""
    m = re.match(r"\s*\[([A-Za-z_]+)\]", str(reason or ""))
    tag = m.group(1).lower() if m else ""
    want = {"down": "sell", "up": "buy"}.get(str(event_dir or "").lower())
    return tag in WITH_MOVE_TAGS and want == side and float(event_risk or 0) >= WITH_MOVE_MIN_EVENT


MAX_LOSERS_PER_DAY = 2        # no revenge trading
AUTO_KILL_10D = -2000         # 26 Nov 2026: automatic kill if the last 10 finished trading days lost more than this
STALE_MAX_MIN = 10            # 26 Nov 2026: entry needs a trade print from the last 10 min


def kill_reason(root, env=None):
    """26 Nov 2026 kill switch. Returns a reason string if the bot must stand down, else ''."""
    env = os.environ if env is None else env
    if str(env.get("BOT_KILL", "")).strip().lower() in ("1", "true", "yes", "on"):
        return "repo variable BOT_KILL is on"
    kp = os.path.join(root, "KILL")
    if os.path.exists(kp):
        try:
            note = open(kp).read().strip()[:120]
        except Exception:
            note = ""
        return "KILL file in repo" + (f" ({note})" if note else "")
    return ""


def auto_kill_reason(daily, today):
    """26 Nov 2026 automatic kill switch: rolling loss of the last 10 FINISHED trading days.
    Turns itself off again when the bad days slide out of the window (halted days count as 0)."""
    past = [float(v) for k, v in sorted(daily.items()) if k < str(today)][-10:]
    s = sum(past)
    return f"AUTO: last {len(past)} days lost ${s:,.0f} (limit ${AUTO_KILL_10D:,})" if s <= AUTO_KILL_10D else ""


def stale_minutes(ts, now):
    """Age of a trade print in minutes, or None if the timestamp is unknown."""
    if ts is None:
        return None
    try:
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=ZoneInfo("UTC"))
        return max(0.0, (now - ts).total_seconds() / 60)
    except Exception:
        return None
GOAL_10D = 0.05               # +5% of the sleeve per 10 trading days
X_DEFAULT = 0.75
X_MIN = 0.75   # 27 Nov 2026: X only predicts move SIZE (never tested on trade results); shares already shrink with wider
               # stops, so X 0.25 cut volatile days twice (24/25 Nov: $17-$225 risk per trade). Floor 0.75.
MOVER_ON = True
# 27 Nov 2026: MOVER is SHADOW-ONLY. 2-year backtest (research/mover/results.md, Alpaca SIP, 155 stocks, 2,505 trades):
# -0.01R/trade (t=-0.48), lost 2024-25, won 2026Q1-Q2, lost Q3; the +0.087R in the 40-day test was luck. Picks are still
# logged to ideas/mover_scan.json (status "shadow") so it can be judged forward; no orders.
MOVER_LIVE = False
GROSS_CAP_X = 1.0      # 27 Nov 2026: Claude intraday positions up to 1.0x account equity (closed every day; was the 30% sleeve)
MAX_NOTIONAL_X = 0.25  # one trade at most 25% of equity
LAST_ENTRY = dtime(15, 15)
FLATTEN_AT = dtime(15, 35)
WAIT_FLATTEN_MIN = 30
WAIT_FLATTEN_MIN_HALF = 60   # 28 Nov 2026: on 27 Nov GitHub ran 11:57 then 14:47 NY - no run near the 12:35 half-day close-out


def session_times(clock, last_entry=LAST_ENTRY, flatten_at=FLATTEN_AT):
    """27 Nov 2026: half days (day after Thanksgiving, Christmas Eve) close 13:00 NY. The fixed 15:15/15:35 times
    would keep positions through the 13:00 close into the weekend. Shift both by (16:00 - today's close).
    Returns (last_entry, flatten_at, close_time_or_None)."""
    try:
        if not getattr(clock, "is_open", False) or getattr(clock, "next_close", None) is None:
            return last_entry, flatten_at, None
        close = clock.next_close.astimezone(NY)
        if close.time() >= dtime(16, 0):
            return last_entry, flatten_at, close.time()
        shift = datetime.combine(close.date(), dtime(16, 0)) - datetime.combine(close.date(), close.time().replace(tzinfo=None))
        le = (datetime.combine(close.date(), last_entry) - shift).time()
        fa = (datetime.combine(close.date(), flatten_at) - shift).time()
        return le, fa, close.time()
    except Exception:
        return last_entry, flatten_at, None

# 12 Nov 2026: rule-based TREND-A (the 16:30-Berlin rule of Felix's eval plan), runs every day without
# needing Claude's ideas.json. Backtest on NQ 2015-Jul 2025 at $750 risk: 786 trades, +0.175R/trade,
# +$103k total, 10 of 11 years positive, max drawdown -$9.7k. Signal from QQQ bars (data only);
# traded in QQQM because QQQ belongs to the swing bot. TREND11 (17:00) is NOT traded here: alone it is
# ~0R (2015-20: +0.001R), it only adds variance, which helps an eval pass but not a bot.
PLAN_ON = True
# 26 Nov 2026: TREND-A is SHADOW ONLY (signal is logged, not traded). Live record 29 Oct-25 Nov: 4 trades, 1 win,
# -$1,010 = the whole Claude-bot loss (idea trades: 27 trades +$396, +5.1R). Its last-60-day backtest is negative too.
# Re-enable (True) only if the shadow log turns positive over 20+ signals.
PLAN_LIVE = False
# 12 Nov 2026 (evening): trade the 3x ETF. With 1x QQQM a $750-risk trade needs ~$130k and was cut to the
# $50k sleeve (avg risk $208). Same rule, same 786 backtest trades, real size limits: $2,663/yr at 1x -> $7,651/yr
# at 3x (2015-20: $4,291/yr, 2021-25: $12,033/yr, 10 of 11 years positive, max drawdown -$8,112).
# 20 stop/target variants tested (stop 0.2-0.5 ATR, target 1.5R-none): none clearly better, rule unchanged.
PLAN_SIGNAL, PLAN_TRADE, PLAN_LEV = "QQQ", "TQQQ", 3.0
PLAN_RISK = 150   # 17 Nov 2026: was 750 = 5x a normal trade; two TREND-A stops (13.+16.11.) = -$1,471, more than the whole loss. QQQ last 60d: 22 trades -4.35R
PLAN_FROM, PLAN_UNTIL = dtime(10, 30), dtime(10, 50)   # GitHub runs drift; no entry after 10:50 NY
PLAN_MOVE, PLAN_MAX_CROSS, PLAN_STOP_ATR, PLAN_TGT_R = 0.004, 2, 0.25, 2.0


# 21 Nov 2026: the VWAP-cross count was taken from IEX bars. IEX is ~2-3% of US volume, so its VWAP is noisy and the
# cross count drifts. 20 Nov: IEX 4 crosses -> skipped; full-volume (yfinance) 2 crosses -> SHORT that hit the 2R target.
# 12-20 Nov: same decision on 6 of 7 days, the 1 flip cost +2R. Use full-volume bars when complete, IEX only as fallback.
def pick_plan_bars(full, iex, last_bar=dtime(10, 25), min_bars=12):
    """Return (bars, source). full = yfinance 5-min QQQ bars for today (lowercase cols, NY index) or None."""
    try:
        if full is not None and len(full) >= min_bars and full.index[-1].time() == last_bar:
            return full, "full volume (yfinance)"
    except Exception:
        pass
    return iex, "IEX (fallback)"


def full_volume_bars(sym, day):
    """Today's 9:30-10:25 5-min bars with consolidated volume from yfinance, or None."""
    try:
        import yfinance as yf
        x = yf.download(sym, period="5d", interval="5m", progress=False, auto_adjust=False, prepost=False)
        if hasattr(x.columns, "levels"):
            x.columns = [c[0] for c in x.columns]
        x.index = x.index.tz_convert(NY)
        x = x[[i.date() == day for i in x.index]].between_time("09:30", "10:25")
        x.columns = [c.lower() for c in x.columns]
        return x[["open", "high", "low", "close", "volume"]]
    except Exception:
        return None


def trend_a_signal(bars, daily):
    """bars: 5-min bars 9:30-10:30 NY (open/high/low/close/volume), daily: >=10 prior daily bars.
    Returns (side 'buy'/'sell'/None, stop_pct, info dict)."""
    if len(bars) < 10 or len(daily) < 10:
        return None, 0.0, {"why": f"not enough bars ({len(bars)} intraday, {len(daily)} daily)"}
    o = float(bars.open.iloc[0]); c = float(bars.close.iloc[-1])
    tp = (bars.high + bars.low + bars.close) / 3
    v = bars.volume.clip(lower=1)
    vw = (tp * v).cumsum() / v.cumsum()
    sgn = [s for s in ((bars.close - vw).apply(lambda x: (x > 0) - (x < 0))) if s != 0]
    crosses = sum(1 for a, b in zip(sgn, sgn[1:]) if a != b)
    mv = c / o - 1
    above = c > float(vw.iloc[-1])
    rng = ((daily.high - daily.low) / daily.close).tail(10).mean()
    stop_pct = PLAN_STOP_ATR * float(rng)
    info = {"move": round(100 * mv, 2), "above_vwap": bool(above), "crosses": crosses, "stop_pct": round(100 * stop_pct, 3)}
    if crosses > PLAN_MAX_CROSS:
        return None, stop_pct, dict(info, why=f"{crosses} VWAP crosses > {PLAN_MAX_CROSS}")
    if mv >= PLAN_MOVE and above:
        return "buy", stop_pct, info
    if mv <= -PLAN_MOVE and not above:
        return "sell", stop_pct, info
    return None, stop_pct, dict(info, why="move < 0.40% or wrong side of VWAP")   # a run starting up to 30 min before FLATTEN_AT waits and flattens on time

KEY = os.environ.get("ALPACA_KEY", "").strip()
SECRET = os.environ.get("ALPACA_SECRET", "").strip()
ROOT = os.path.dirname(os.path.abspath(__file__))
IDEAS = os.path.join(ROOT, "ideas", "ideas.json")
STATE_DIR = os.path.join(ROOT, "state")
LOG_DIR = os.path.join(ROOT, "logs")

lines = []


def log(msg=""):
    print(msg, flush=True)
    lines.append(msg)


def f(x):
    return float(x) if x is not None else 0.0


def cid(day, idea_id, stop, target):
    # stop/target are stored in the order id, so later runs can always re-attach a stop
    safe = re.sub(r"[^a-z0-9]", "", str(idea_id).lower())[:12] or "x"
    t = f"{target:.2f}" if target else "0"
    return f"claude-{day:%Y%m%d}-{safe}-s{stop:.2f}-t{t}"


def parse_cid(c):
    m = re.match(r"claude-(\d{8})-([a-z0-9]+)-s([\d.]+)-t([\d.]+)$", c or "")
    if not m:
        return None
    return {"day": m.group(1), "id": m.group(2), "stop": float(m.group(3)), "target": float(m.group(4)) or None}


# 17 Nov 2026: let winners run, cut losers at 1R.
# +1R reached -> stop to entry (breakeven). +1.5R -> trail the stop 1R behind the best price seen
# and lift the take-profit to 4R, so a big trend day is not cut off at 2R. A fall back from the peak
# hits the trailing stop = the "early call" when the raised target is no longer likely.
BE_AT_R, TRAIL_AT_R, TRAIL_GAP_R, RAISED_TGT_R = 1.0, 1.5, 1.0, 4.0


def manage_levels(long, entry, stop0, peak, cur_stop):
    """Returns (new_stop or None, new_target or None). peak = best price since entry."""
    r = abs(entry - stop0)
    if r <= 0:
        return None, None
    best_r = ((peak - entry) if long else (entry - peak)) / r
    want, tgt = None, None
    if best_r >= TRAIL_AT_R:
        want = peak - TRAIL_GAP_R * r if long else peak + TRAIL_GAP_R * r
        tgt = entry + RAISED_TGT_R * r if long else entry - RAISED_TGT_R * r
    elif best_r >= BE_AT_R:
        want = entry
    if want is None:
        return None, None
    better = (want > cur_stop + 0.005) if long else (want < cur_stop - 0.005)
    return (round(want, 2) if better else None), (round(tgt, 2) if tgt else None)


# 18 Nov 2026 (night worker): no trades in a stock's first 2 trading days. 51 big US IPOs 2017-2025 (yfinance):
# day-1 first-trade open -> close median -3.0%, up only 35%, std 12.7%; day 2 open -> close median -1.4%, up 45%.
# Longs lose on average, shorts are rarely borrowable, stops gap through halts. Anthropic IPO trades 19 Nov.
MIN_LISTED_DAYS = 3


def new_listing_reason(n_daily_bars):
    """None if OK, else the reject reason. n_daily_bars = daily bars in the last ~10 calendar days incl. today."""
    if n_daily_bars is None:
        return None          # data error -> do not block
    if n_daily_bars < MIN_LISTED_DAYS:
        return f"new listing ({n_daily_bars} trading days): IPO days 1-2 skipped (day-1 open->close median -3%, n51)"
    return None


def side_enum(s):
    return OrderSide.BUY if s == "buy" else OrderSide.SELL


def main():
    if not KEY or not SECRET:
        log("ERROR: ALPACA_KEY / ALPACA_SECRET missing.")
        sys.exit(1)
    tc = TradingClient(KEY, SECRET, paper=True)   # PAPER ONLY
    dc = StockHistoricalDataClient(KEY, SECRET)

    now = datetime.now(NY)
    today = now.date()
    day_start = datetime.combine(today, dtime(4, 0), NY)
    log(f"=== Claude bot | {now:%Y-%m-%d %H:%M} NY ===")

    clock = tc.get_clock()
    LAST_ENTRY, FLATTEN_AT, close_t = session_times(clock)
    if close_t and close_t < dtime(16, 0):
        log(f"EARLY CLOSE {close_t:%H:%M} NY today -> last entry {LAST_ENTRY:%H:%M}, flatten {FLATTEN_AT:%H:%M}")
    acct = tc.get_account()
    equity = f(acct.equity)
    sleeve = equity * SLEEVE_SHARE

    def last_trade(sym):
        return dc.get_stock_latest_trade(StockLatestTradeRequest(
            symbol_or_symbols=sym, feed=DataFeed.IEX))[sym]

    def price_of(sym):
        return f(last_trade(sym).price)

    def recent_mult():
        """17 Nov 2026: recent-window check. TREND-A's last 60 days (nightly scorecard) < 0R -> half size."""
        try:
            t = json.load(open(os.path.join(STATE_DIR, "regime_score.json")))["trend_a_last_60d"]
            if float(t["total_R"]) < 0:
                log(f"[plana] recent window: last 60d {t['trades']} trades {t['total_R']}R < 0 -> size x0.5")
                return 0.5
        except Exception:
            pass
        return 1.0

    def plan_idea():
        """TREND-A as an idea dict for the normal pipeline, or None."""
        if not PLAN_ON or not (PLAN_FROM <= now.time() < PLAN_UNTIL):
            return None
        try:
            t0 = datetime.combine(today, dtime(9, 30), NY); t1 = datetime.combine(today, dtime(10, 30), NY)
            b = dc.get_stock_bars(StockBarsRequest(symbol_or_symbols=PLAN_SIGNAL, start=t0, end=t1,
                                  timeframe=TimeFrame(5, TimeFrameUnit.Minute), feed=DataFeed.IEX)).df
            b = b.reset_index(level=0, drop=True) if hasattr(b.index, "levels") else b
            b = b[b.index < t1]
            d = dc.get_stock_bars(StockBarsRequest(symbol_or_symbols=PLAN_SIGNAL, timeframe=TimeFrame.Day,
                                  start=t0 - timedelta(days=25), end=t0, feed=DataFeed.IEX)).df
            d = d.reset_index(level=0, drop=True) if hasattr(d.index, "levels") else d
            d = d[d.index < t0]
        except Exception as e:
            log(f"[plana] no data ({e})"); return None
        b, src = pick_plan_bars(full_volume_bars(PLAN_SIGNAL, today), b)
        side, stop_pct, info = trend_a_signal(b, d)
        log(f"[plana] TREND-A check {PLAN_SIGNAL} [{src}]: {info}")
        if not side:
            return None
        if not PLAN_LIVE:
            log(f"[plana] SHADOW ONLY: TREND-A says {side.upper()} - not traded (PLAN_LIVE off, 26 Nov 2026)")
            results.append({"id": "plana", "symbol": PLAN_TRADE, "status": "shadow", "why": f"would {side}"})
            return None
        px = price_of(PLAN_TRADE); s = 1 if side == "buy" else -1
        return {"id": "plana", "symbol": PLAN_TRADE, "side": side, "entry_type": "market",
                "stop": round(px * (1 - s * PLAN_LEV * stop_pct), 2), "target": round(px * (1 + s * PLAN_TGT_R * PLAN_LEV * stop_pct), 2),
                "risk_usd": PLAN_RISK * recent_mult(), "fixed_risk": True, "valid_until": f"{PLAN_UNTIL:%H:%M}",
                "reason": f"rule TREND-A: move {info['move']}%, {'above' if side == 'buy' else 'below'} VWAP, {info['crosses']} crosses"}

    def mover_ideas():
        """27 Nov 2026: MOVER rule ideas for the slot that is due now (each slot once a day), else []."""
        if not MOVER_ON:
            return []
        sp = os.path.join(STATE_DIR, "mover_slots.json")
        try:
            st = json.load(open(sp))
        except Exception:
            st = {}
        if st.get("date") != str(today):
            st = {"date": str(today), "done": [], "entered": []}
        slot = mover_scan.due_slot(now.strftime("%H:%M"), st["done"])
        if not slot:
            return []
        left = mover_scan.MAX_PER_DAY - len(st["entered"])
        st["done"].append(slot)
        out = []
        try:
            if left > 0:
                syms = [x for x in mover_scan.universe() if x not in SWING_SYMBOLS]
                intra, dly = mover_scan.fetch_yf(syms, today)
                cands = [c for c in mover_scan.candidates(intra, dly, slot) if c["symbol"] not in st["entered"]][:left]
                news = mover_scan.headlines(KEY, SECRET, [c["symbol"] for c in cands], now - timedelta(hours=24)) if cands else {}
                log(f"[mover] slot {slot}: {len(intra)} stocks scanned, {len(cands)} picked" + ("" if MOVER_LIVE else " (SHADOW ONLY, no orders)"))
                for c in cands:
                    st["entered"].append(c["symbol"])
                    out.append({"id": ("mv" + c["symbol"].lower())[:12], "symbol": c["symbol"], "side": c["side"],
                                "entry_type": "market", "stop": c["stop"], "target": c["target"],
                                "risk_usd": mover_scan.RISK_PCT * equity, "auto": True, "valid_until": "15:15",
                                "reason": f"[mover] {c['move']:+.1f}% rvol {c['rvol']}x, {'above' if c['side'] == 'buy' else 'below'} VWAP {c['vwap']}"
                                          + (f" | news: {news[c['symbol']]}" if c['symbol'] in news else " | no headline found")})
            else:
                log(f"[mover] slot {slot}: daily max {mover_scan.MAX_PER_DAY} reached")
        except Exception as e:
            log(f"[mover] slot {slot}: scan failed ({e}) -> no mover trades this slot")
        if not MOVER_LIVE:
            for o in out:
                results.append({"id": o["id"], "symbol": o["symbol"], "status": "shadow", "why": o["reason"][:120]})
        try:
            json.dump(st, open(sp, "w"))
            json.dump({"updated_ny": now.strftime("%Y-%m-%d %H:%M"), "slot": slot, "live": MOVER_LIVE, "ideas": out},
                      open(os.path.join(ROOT, "ideas", "mover_scan.json"), "w"), indent=1)
        except Exception:
            pass
        return out if MOVER_LIVE else []

    def claude_positions():
        return [p for p in tc.get_all_positions() if p.symbol not in SWING_SYMBOLS]

    def open_orders():
        return tc.get_orders(GetOrdersRequest(status=QueryOrderStatus.OPEN, limit=500, nested=True))

    def today_closed_orders():
        return tc.get_orders(GetOrdersRequest(status=QueryOrderStatus.CLOSED, after=day_start,
                                              limit=500, nested=True))

    def day_pnl():
        """Claude's P&L today = cash flow of today's fills + value of what is still open.
        (Claude never holds overnight, so the day starts at 0.)"""
        cash = 0.0
        for o in today_closed_orders():
            for leg in [o] + list(o.legs or []):
                if leg.symbol in SWING_SYMBOLS or not leg.filled_qty or f(leg.filled_qty) == 0:
                    continue
                v = f(leg.filled_qty) * f(leg.filled_avg_price)
                cash += v if leg.side == OrderSide.SELL else -v
        for o in open_orders():   # partially filled orders still open
            for leg in [o] + list(o.legs or []):
                if leg.symbol in SWING_SYMBOLS or not leg.filled_qty or f(leg.filled_qty) == 0:
                    continue
                v = f(leg.filled_qty) * f(leg.filled_avg_price)
                cash += v if leg.side == OrderSide.SELL else -v
        held = sum(f(p.qty) * f(p.current_price) for p in claude_positions())
        # 6 Nov 2026 fix: positions carried in from an earlier day were opened (cash out) yesterday, so the
        # cash method counted their whole value as today's loss (5 Nov showed -$21,410 instead of about -$560
        # and halted the bot all day). Subtract their value at the start of the day.
        return cash + held - start_value

    def losers_today():
        """Today's Claude trades that hit their stop (stop legs of today's brackets that filled)."""
        n = 0
        for o in today_closed_orders():
            if not (o.client_order_id or "").startswith(f"claude-{today:%Y%m%d}-"):
                continue
            for leg in list(o.legs or []):
                if leg.filled_qty and f(leg.filled_qty) > 0 and leg.order_type is not None and "stop" in str(leg.order_type.value):
                    n += 1
        return n

    def flatten(why):
        log(f"FLATTEN ({why}): cancelling Claude orders and closing Claude positions")
        for o in open_orders():
            if o.symbol not in SWING_SYMBOLS:
                try:
                    tc.cancel_order_by_id(o.id)
                except Exception as e:
                    log(f"  cancel {o.symbol} failed: {e}")
        time.sleep(2)
        for p in claude_positions():
            try:
                tc.close_position(p.symbol)
                log(f"  closed {p.symbol} {p.qty}")
            except Exception as e:
                log(f"  close {p.symbol} failed: {e}")

    os.makedirs(STATE_DIR, exist_ok=True)
    os.makedirs(LOG_DIR, exist_ok=True)
    daily_path = os.path.join(STATE_DIR, "claude_daily.json")
    try:
        daily = json.load(open(daily_path))
    except Exception:
        daily = {}

    halted = False
    results = []
    # 17 Nov 2026: losing-streak brake from the last BRAKE_DAYS finished days
    _past = [v for k, v in sorted(daily.items()) if k < f"{today:%Y-%m-%d}"]
    STREAK_MULT, _why = size_mult_from_history(_past)
    BRAKE_ON = STREAK_MULT != 1.0
    if _why:
        log(_why)

    # start-of-day value of positions carried in from an earlier day (marks = last status of that day)
    sv_path = os.path.join(STATE_DIR, "claude_daystart.json")
    try:
        sv = json.load(open(sv_path))
    except Exception:
        sv = {}
    if sv.get("date") != str(today):
        start_value = 0.0
        try:
            prev = json.load(open(os.path.join(STATE_DIR, "claude_status.json")))
            if not str(prev.get("updated_ny", "")).startswith(str(today)):
                # 2 Dec 2026 fix: the last status of 1 Dec was written just BEFORE the 15:35 close-out, so AMD
                # (already sold) counted as carried in and today's P&L read -$6,539 -> false halt. Only count
                # positions that are really still held now.
                held_now = {p.symbol for p in claude_positions()}
                start_value = sum(float(p["qty"]) * float(p["price"]) for p in prev.get("claude_positions", [])
                                  if p.get("symbol") in held_now)
        except Exception:
            pass
        sv = {"date": str(today), "start_value": round(start_value, 2)}
        json.dump(sv, open(sv_path, "w"), indent=1)
    start_value = float(sv.get("start_value", 0.0))
    if start_value:
        log(f"Carried-in positions worth ${start_value:,.2f} at the start of the day (subtracted from today's P&L).")

    # risk multiplier X
    X, x_note = X_DEFAULT, "stale/missing -> default"
    EV_RISK, EV_DIR = 0.0, ""
    try:
        rx = json.load(open(os.path.join(ROOT, "ideas", "risk_x.json")))
        if rx.get("date") == str(today):
            X, x_note = min(1.5, max(X_MIN, float(rx["X"]))), rx.get("news_note", "")
            EV_RISK, EV_DIR = float(rx.get("event_risk", 0) or 0), str(rx.get("event_dir", "") or "")
    except Exception:
        pass
    log(f"Risk multiplier X = {X:.2f} ({x_note})")

    # regime of the day (agent's event check). Only today's file counts; anything broken -> normal day.
    REG = {"mode": "normal", "size_mult": 1.0, "plan_ok": True, "flatten": False,
           "reason": "no regime file for today -> normal day"}
    try:
        rg = json.load(open(os.path.join(ROOT, "ideas", "regime.json")))
        if rg.get("date") == str(today):
            REG = {"mode": str(rg.get("mode", "normal")),
                   "size_mult": min(1.0, max(0.0, float(rg.get("size_mult", 1.0)))),   # can only shrink
                   "plan_ok": bool(rg.get("plan_ok", True)), "flatten": bool(rg.get("flatten", False)),
                   "reason": str(rg.get("reason", ""))[:300]}
    except FileNotFoundError:
        pass
    except Exception as e:
        log(f"regime.json unreadable ({e}) -> normal day")
    log(f"Regime: {REG['mode'].upper()} | size x{REG['size_mult']:.2f} | TREND-A {'on' if REG['plan_ok'] else 'OFF (veto)'}"
        f"{' | FLATTEN' if REG['flatten'] else ''} ({REG['reason']})")
    regime_halt = False

    # 5 Nov 2026 fix: GitHub started runs at 15:31 and 16:23 NY, so no run hit 15:35-16:00 and
    # 4 positions stayed open overnight. A run that starts in the 30 min before FLATTEN_AT now waits for it.
    if clock.is_open and claude_positions():
        secs = (datetime.combine(today, FLATTEN_AT, NY) - now).total_seconds()
        wait_min = WAIT_FLATTEN_MIN_HALF if (close_t and close_t < dtime(16, 0)) else WAIT_FLATTEN_MIN
        if 0 < secs <= wait_min * 60:
            log(f"Positions open, {secs/60:.0f} min to the {FLATTEN_AT:%H:%M} close-out -> waiting for it in this run.")
            time.sleep(secs + 5)
            now = datetime.now(NY); clock = tc.get_clock()

    # 12 Nov 2026: GitHub drops most scheduled runs, so a run starting 10:10-10:30 NY waits for the TREND-A check.
    if PLAN_ON and PLAN_LIVE and clock.is_open and dtime(10, 10) <= now.time() < PLAN_FROM:   # 27 Nov: no wait while shadow-only (would miss the 9:55 MOVER slot)
        secs = (datetime.combine(today, PLAN_FROM, NY) - now).total_seconds() + 20
        log(f"[plana] waiting {secs/60:.1f} min for the 10:30 TREND-A check")
        time.sleep(secs)
        now = datetime.now(NY); clock = tc.get_clock()

    KILL = kill_reason(ROOT) or auto_kill_reason(daily, today)
    if KILL:
        log(f"KILL SWITCH: {KILL}")

    if not clock.is_open:
        log("Market closed. Nothing to manage." + (" WARNING: Claude positions still open (will be closed at the next open)." if claude_positions() else ""))
    else:
        # leftovers from an earlier day (missed close-out) -> close at once
        entered_today = set()
        for o in today_closed_orders():
            if o.client_order_id and o.client_order_id.startswith(f"claude-{today:%Y%m%d}-") and f(o.filled_qty) > 0:
                entered_today.add(o.symbol)
        for p_ in claude_positions():
            if p_.symbol not in entered_today:
                log(f"{p_.symbol}: position from an earlier day (no overnight trades allowed) -> closing now")
                try:
                    for o in open_orders():
                        if o.symbol == p_.symbol: tc.cancel_order_by_id(o.id)
                    time.sleep(1); tc.close_position(p_.symbol)
                except Exception as e:
                    log(f"  close {p_.symbol} failed: {e}")
        pnl = day_pnl()
        log(f"Account equity ${equity:,.0f} | Claude sleeve ${sleeve:,.0f} | Claude P&L today ${pnl:,.2f}")

        # ---- 1. Daily loss stop ----
        if pnl <= DAILY_LOSS_STOP:
            flatten(f"daily loss {pnl:,.0f} <= {DAILY_LOSS_STOP}")
            halted = True

        # ---- 1a. Kill switch (26 Nov 2026) ----
        elif KILL:
            if claude_positions() or any(o.symbol not in SWING_SYMBOLS for o in open_orders()):
                flatten(f"KILL SWITCH: {KILL}")
            else:
                log(f"KILL SWITCH on ({KILL}): no positions, no new entries.")

        # ---- 1b. Regime says: get out and stand aside ----
        elif REG["flatten"] and now.time() < FLATTEN_AT:
            if claude_positions() or any(o.symbol not in SWING_SYMBOLS for o in open_orders()):
                flatten(f"regime {REG['mode']}: {REG['reason']}")
            else:
                log("Regime FLATTEN is on: no positions, no new entries.")
            regime_halt = True

        # ---- 2. End of day ----
        elif now.time() >= FLATTEN_AT:
            if claude_positions() or any(o.symbol not in SWING_SYMBOLS for o in open_orders()):
                flatten("end of day, no overnight trades")

        else:
            # ---- 3. Cancel requests + expired entries ----
            try:
                ideas = json.load(open(IDEAS))
            except Exception as e:
                ideas = {"ideas": [], "cancel": []}
                log(f"No readable ideas.json ({e})")
            if str(ideas.get("written_at", ""))[:10] != f"{today:%Y-%m-%d}":
                if ideas.get("ideas"): log(f"ideas.json is from {str(ideas.get('written_at',''))[:10]}, not today -> ignored")
                ideas = {"ideas": [], "cancel": []}
            pi = plan_idea()
            if pi and not REG["plan_ok"]:
                log(f"[plana] VETO by regime ({REG['mode']}): TREND-A {pi['side']} signal NOT traded today ({REG['reason']})")
                results.append({"id": "plana", "symbol": pi["symbol"], "status": "vetoed", "why": f"regime {REG['mode']}"})
                pi = None
            if pi:
                ideas = dict(ideas, ideas=list(ideas.get("ideas", [])) + [pi])
            mv_ideas = mover_ideas()
            if mv_ideas:
                ideas = dict(ideas, ideas=list(ideas.get("ideas", [])) + mv_ideas)
            by_id = {re.sub(r"[^a-z0-9]", "", str(i.get("id", "")).lower())[:12]: i
                     for i in ideas.get("ideas", [])}
            cancel_ids = {re.sub(r"[^a-z0-9]", "", str(c).lower())[:12] for c in ideas.get("cancel", [])}

            for o in open_orders():
                info = parse_cid(o.client_order_id)
                if not info or info["day"] != f"{today:%Y%m%d}":
                    continue
                if f(o.filled_qty) > 0:
                    continue   # already in the trade
                idea = by_id.get(info["id"], {})
                vu = idea.get("valid_until")
                expired = False
                if vu:
                    try:
                        hh, mm = map(int, vu.split(":"))
                        expired = now.time() >= dtime(hh, mm)
                    except Exception:
                        pass
                if info["id"] in cancel_ids or expired:
                    tc.cancel_order_by_id(o.id)
                    log(f"Cancelled unfilled entry {o.symbol} ({'requested' if info['id'] in cancel_ids else 'expired'})")

            # ---- 4. Safety: every Claude position must have a stop ----
            time.sleep(1)
            oo = open_orders()
            live = {"new", "accepted", "held", "partially_filled", "pending_new", "accepted_for_bidding",
                    "pending_replace", "replaced"}
            all_today = tc.get_orders(GetOrdersRequest(status=QueryOrderStatus.ALL, after=day_start,
                                                       limit=500, nested=True))
            for p in claude_positions():
                qty = abs(f(p.qty))
                exit_side = OrderSide.SELL if f(p.qty) > 0 else OrderSide.BUY
                has_exit = False
                for o in list(all_today) + list(oo):
                    for leg in [o] + list(o.legs or []):
                        if (leg.symbol == p.symbol and leg.side == exit_side
                                and str(getattr(leg.status, "value", leg.status)) in live):
                            has_exit = True
                if has_exit:
                    continue
                # find the entry order to read stop/target
                info = None
                for o in today_closed_orders() + list(oo):
                    if o.symbol == p.symbol and parse_cid(o.client_order_id):
                        info = parse_cid(o.client_order_id)
                        break
                if not info:
                    log(f"{p.symbol}: position without stop and unknown plan -> closing for safety")
                    tc.close_position(p.symbol)
                    continue
                try:
                    if info["target"]:
                        tc.submit_order(LimitOrderRequest(
                            symbol=p.symbol, qty=int(qty), side=exit_side, time_in_force=TimeInForce.DAY,
                            order_class=OrderClass.OCO, limit_price=info["target"],
                            take_profit=TakeProfitRequest(limit_price=info["target"]),
                            stop_loss=StopLossRequest(stop_price=info["stop"])))
                    else:
                        tc.submit_order(StopOrderRequest(symbol=p.symbol, qty=int(qty), side=exit_side,
                                                         time_in_force=TimeInForce.DAY, stop_price=info["stop"]))
                    log(f"{p.symbol}: attached stop {info['stop']} / target {info['target']}")
                except Exception as e:
                    log(f"{p.symbol}: could not attach stop ({e}) -> closing for safety")
                    tc.close_position(p.symbol)

            # ---- 4b. Manage winners (17 Nov 2026): breakeven, trailing stop, raised target ----
            peaks_path = os.path.join(STATE_DIR, "claude_peaks.json")
            try:
                peaks = json.load(open(peaks_path))
            except Exception:
                peaks = {}
            peaks = {k: v for k, v in peaks.items() if k.startswith(f"{today:%Y%m%d}")}
            try:
                oo2 = open_orders()
                for p in claude_positions():
                    long = f(p.qty) > 0
                    entry, px = f(p.avg_entry_price), f(p.current_price)
                    info = None
                    for o in today_closed_orders() + list(oo2):
                        if o.symbol == p.symbol and parse_cid(o.client_order_id):
                            info = parse_cid(o.client_order_id); break
                    if not info or not px:
                        continue
                    key = f"{today:%Y%m%d}-{p.symbol}"
                    pk = peaks.get(key, entry)
                    pk = max(pk, px) if long else min(pk, px)
                    peaks[key] = pk
                    exit_side = OrderSide.SELL if long else OrderSide.BUY
                    stop_leg, tgt_leg = None, None
                    # 17 Nov fix: a bracket's stop leg is "held" and does NOT show up in the OPEN order list;
                    # it only shows as a leg of today's (filled) parent order -> search all of today's orders.
                    for o in list(all_today) + list(oo2):
                        for leg in [o] + list(o.legs or []):
                            if leg.symbol != p.symbol or leg.side != exit_side:
                                continue
                            if str(getattr(leg.status, "value", leg.status)) not in live:
                                continue
                            if getattr(leg, "stop_price", None):
                                stop_leg = leg
                            elif getattr(leg, "limit_price", None):
                                tgt_leg = leg
                    if not stop_leg:
                        continue
                    r0 = abs(entry - info["stop"]) or 1
                    log(f"{p.symbol}: now {((px - entry) if long else (entry - px)) / r0:+.2f}R, best {((pk - entry) if long else (entry - pk)) / r0:+.2f}R, stop {f(stop_leg.stop_price):.2f}")
                    new_stop, new_tgt = manage_levels(long, entry, info["stop"], pk, f(stop_leg.stop_price))
                    if new_stop:
                        tc.replace_order_by_id(stop_leg.id, ReplaceOrderRequest(stop_price=new_stop))
                        log(f"{p.symbol}: stop moved {f(stop_leg.stop_price):.2f} -> {new_stop} (best {pk:.2f}, entry {entry:.2f})")
                    if new_tgt and tgt_leg and ((long and new_tgt > f(tgt_leg.limit_price)) or (not long and new_tgt < f(tgt_leg.limit_price))):
                        tc.replace_order_by_id(tgt_leg.id, ReplaceOrderRequest(limit_price=new_tgt))
                        log(f"{p.symbol}: target raised {f(tgt_leg.limit_price):.2f} -> {new_tgt} (4R, trend running)")
            except Exception as e:
                log(f"manage winners failed ({e}) -> stops unchanged")
            try:
                json.dump(peaks, open(peaks_path, "w"))
            except Exception:
                pass

            # ---- 5. New entries ----
            if now.time() >= LAST_ENTRY:
                log(f"After {LAST_ENTRY:%H:%M} NY: no new entries.")
            else:
                existing = set()
                for o in today_closed_orders() + list(open_orders()):
                    if o.client_order_id and o.client_order_id.startswith(f"claude-{today:%Y%m%d}-"):
                        info = parse_cid(o.client_order_id)
                        if info:
                            existing.add(info["id"])

                # current exposure and risk
                def exposure_and_risk():
                    gross, risk = 0.0, 0.0
                    for p in claude_positions():
                        gross += abs(f(p.market_value))
                    for o in open_orders():
                        info = parse_cid(o.client_order_id)
                        if not info:
                            continue
                        q = f(o.qty) - f(o.filled_qty)
                        px = f(o.limit_price) or f(o.stop_price)
                        if q > 0 and px:
                            gross += q * px
                            risk += q * abs(px - info["stop"])
                    for p in claude_positions():
                        info = None
                        for o in today_closed_orders():
                            if o.symbol == p.symbol and parse_cid(o.client_order_id):
                                info = parse_cid(o.client_order_id)
                                break
                        if info:
                            risk += abs(f(p.qty)) * abs(f(p.current_price) - info["stop"])
                        else:
                            risk += MAX_RISK_PER_TRADE
                    return gross, risk

                for raw in ideas.get("ideas", []):
                    iid = re.sub(r"[^a-z0-9]", "", str(raw.get("id", "")).lower())[:12]
                    sym = str(raw.get("symbol", "")).upper().strip()
                    tag = f"[{iid} {sym}]"
                    if not iid or iid in existing:
                        continue
                    try:
                        side = raw["side"].lower()
                        etype = raw.get("entry_type", "market").lower()
                        stop = float(raw["stop"])
                        target = float(raw["target"]) if raw.get("target") else None
                        risk_usd = float(raw["risk_usd"])
                    except Exception as e:
                        log(f"{tag} REJECTED: missing/invalid field ({e})")
                        continue

                    def reject(why):
                        log(f"{tag} REJECTED: {why}")
                        results.append({"id": iid, "symbol": sym, "status": "rejected", "why": why})

                    if sym in SWING_SYMBOLS:
                        reject("swing bot symbol"); continue
                    # one Claude trade per symbol at a time (11 Nov fix: a rejected DELL idea retried later and
                    # filled on top of its own resized copy -> 34 sh / ~$560 risk instead of ~$300)
                    busy = {p.symbol for p in claude_positions()} | {
                        o.symbol for o in open_orders() if parse_cid(o.client_order_id)} | {
                        o.symbol for o in today_closed_orders()
                        if parse_cid(o.client_order_id) and f(getattr(o, "filled_qty", 0)) > 0}
                    if sym in busy:
                        log(f"{tag} skipped: Claude already traded/holds {sym} today"); continue
                    if side not in ("buy", "sell") or etype not in ("market", "limit", "stop"):
                        reject("side must be buy/sell, entry_type market/limit/stop"); continue
                    if risk_usd <= 0:
                        reject("risk must be > 0"); continue
                    # 17 Nov 2026: X (live market read) now also shrinks TREND-A. Before, fixed_risk ignored X, so on 16.11.
                    # X was 0.35 but TREND-A still risked the full $750.
                    auto = bool(raw.get("auto"))
                    tmult, twhy = tag_policy(raw.get("reason", ""), datetime.now(NY).time()) if not auto else (1.0, "")
                    if twhy:
                        reject(twhy); continue
                    wm = with_move(raw.get("reason", ""), side, EV_RISK, EV_DIR)
                    x_use = max(X, WITH_MOVE_X_FLOOR) if wm else X
                    if auto:
                        x_use = 1.0   # MOVER: sized as backtested (no X, no streak brake, no loser limit; regime still applies)
                    risk_usd = min(risk_usd * x_use, MAX_RISK_PER_TRADE) * tmult
                    if wm:
                        log(f"{tag} WITH THE MOVE ({side} on a '{EV_DIR}' day, event_risk {EV_RISK:.2f}): X {X:.2f} -> {x_use:.2f}, no brake")
                    if tmult != 1.0:
                        log(f"{tag} setup size x{tmult} (per-setup rule 19 Nov)")
                    if BRAKE_ON and not wm and not auto:
                        risk_usd *= STREAK_MULT
                    if REG["size_mult"] <= 0:
                        reject(f"regime {REG['mode']}: size 0 today"); continue
                    risk_usd *= REG["size_mult"]   # agent's event check: can only shrink
                    if not auto and losers_today() >= MAX_LOSERS_PER_DAY:
                        reject(f"{MAX_LOSERS_PER_DAY} losing trades today -> no new entries (no revenge trading)"); continue
                    try:
                        asset = tc.get_asset(sym)
                    except Exception:
                        reject("unknown symbol"); continue
                    if not asset.tradable:
                        reject("not tradable"); continue
                    if side == "sell" and not (asset.shortable and asset.easy_to_borrow):
                        reject("not shortable"); continue

                    try:
                        nd = len(dc.get_stock_bars(StockBarsRequest(symbol_or_symbols=sym, timeframe=TimeFrame.Day,
                                 start=now - timedelta(days=10), feed=DataFeed.IEX)).df)
                    except Exception:
                        nd = None
                    why_new = new_listing_reason(nd)
                    if why_new:
                        reject(why_new); continue

                    lt = last_trade(sym)
                    last = f(lt.price)
                    age = stale_minutes(getattr(lt, "timestamp", None), datetime.now(NY))
                    if age is not None and age > STALE_MAX_MIN:
                        reject(f"stale price: last trade {age:.0f} min old (> {STALE_MAX_MIN})"); continue
                    if last <= 0:
                        reject("no valid last price"); continue
                    entry = last if etype == "market" else float(raw.get("entry_price") or 0)
                    if entry <= 0:
                        reject("entry_price missing"); continue
                    if abs(entry / last - 1) > 0.10:
                        reject(f"entry {entry} is >10% away from price {last}"); continue
                    long = side == "buy"
                    if (long and stop >= entry) or (not long and stop <= entry):
                        reject(f"stop {stop} on wrong side of entry {entry}"); continue
                    if target and ((long and target <= entry) or (not long and target >= entry)):
                        reject(f"target {target} on wrong side of entry {entry}"); continue
                    if etype == "limit" and ((long and entry > last) or (not long and entry < last)):
                        reject(f"limit {entry} would fill immediately (price {last}); use market"); continue
                    if etype == "stop" and ((long and entry < last) or (not long and entry > last)):
                        reject(f"stop-entry {entry} already passed (price {last})"); continue
                    dist = abs(entry - stop)
                    if dist / entry < 0.001 or dist / entry > 0.15:
                        reject(f"stop distance {dist / entry:.2%} unrealistic"); continue
                    qty = math.floor(risk_usd / dist)
                    if qty < 1:
                        reject("risk too small for 1 share"); continue

                    gross, open_risk = exposure_and_risk()
                    if open_risk + qty * dist > MAX_OPEN_RISK:
                        reject(f"total open risk would be ${open_risk + qty * dist:,.0f} > ${MAX_OPEN_RISK:,}"); continue
                    gross_cap = equity * GROSS_CAP_X
                    if qty * entry > equity * MAX_NOTIONAL_X:
                        qty = math.floor(equity * MAX_NOTIONAL_X / entry)
                        log(f"{tag} size capped to {MAX_NOTIONAL_X:.0%} of equity: {qty} sh, risk ${qty * dist:,.0f}")
                        if qty < 1:
                            reject("too big for one trade"); continue
                    if (raw.get("fixed_risk") or auto) and gross + qty * entry > gross_cap:
                        # 12 Nov 2026: a 0.57% QQQ stop needs ~$130k of QQQM for $750 risk; shrink to what fits the sleeve
                        qty = math.floor(max(0.0, gross_cap - gross) / entry)
                        log(f"{tag} size capped to the intraday limit: {qty} sh, risk ${qty * dist:,.0f} instead of ${risk_usd:,.0f}")
                        if qty < 1:
                            reject("no room left in the sleeve"); continue
                    if gross + qty * entry > gross_cap:
                        reject(f"Claude positions would be ${gross + qty * entry:,.0f} > intraday limit ${gross_cap:,.0f}"); continue

                    client_id = cid(today, iid, stop, target)
                    common = dict(symbol=sym, qty=qty, side=side_enum(side), time_in_force=TimeInForce.DAY,
                                  client_order_id=client_id)
                    if target:
                        common.update(order_class=OrderClass.BRACKET,
                                      take_profit=TakeProfitRequest(limit_price=round(target, 2)),
                                      stop_loss=StopLossRequest(stop_price=round(stop, 2)))
                    else:
                        common.update(order_class=OrderClass.OTO,
                                      stop_loss=StopLossRequest(stop_price=round(stop, 2)))
                    try:
                        if etype == "market":
                            req = MarketOrderRequest(**common)
                        elif etype == "limit":
                            req = LimitOrderRequest(limit_price=round(entry, 2), **common)
                        else:
                            req = StopOrderRequest(stop_price=round(entry, 2), **common)
                        tc.submit_order(req)
                    except Exception as e:
                        if etype == "stop":
                            # some brackets don't accept stop entries: plain stop entry, stop gets attached later
                            common.pop("order_class", None); common.pop("take_profit", None); common.pop("stop_loss", None)
                            try:
                                tc.submit_order(StopOrderRequest(stop_price=round(entry, 2), **common))
                            except Exception as e2:
                                reject(f"Alpaca refused: {e2}"); continue
                        else:
                            reject(f"Alpaca refused: {e}"); continue
                    log(f"{tag} PLACED {'LONG' if long else 'SHORT'} {qty} sh, {etype} entry ~{entry:.2f}, "
                        f"stop {stop}, target {target}, risk ~${qty * dist:,.0f}  ({raw.get('reason', '')})")
                    results.append({"id": iid, "symbol": sym, "status": "placed", "qty": qty,
                                    "side": side, "entry": round(entry, 2), "stop": stop, "target": target,
                                    "risk": round(qty * dist)})

        daily[str(today)] = round(day_pnl(), 2)

    def goal10():
        days = sorted(daily)[-10:]
        got = sum(daily[d] for d in days)
        target = GOAL_10D * 50000
        return {"block_days": len(days), "pnl": round(got, 2), "target": target,
                "status": "on track" if got >= target * len(days) / 10 else "BEHIND (do not size up to catch up)"}

    # ---- 6. Status for Claude (state/claude_status.json) and the README scoreboard ----
    acct = tc.get_account()
    equity = f(acct.equity)
    poss = tc.get_all_positions()
    oo = open_orders()
    claude_total = sum(daily.values())
    total_pnl = equity - 100000
    status = {
        "updated_ny": now.strftime("%Y-%m-%d %H:%M"),
        "market_open": clock.is_open,
        "halted_today": halted,
        "kill_switch": KILL or False,
        "equity": round(equity, 2),
        "claude_pnl_today": daily.get(str(today), 0.0),
        "claude_pnl_total": round(claude_total, 2),
        "swing_pnl_total": round(total_pnl - claude_total, 2),
        "claude_positions": [{"symbol": p.symbol, "qty": f(p.qty), "avg": f(p.avg_entry_price),
                              "price": f(p.current_price), "pnl": f(p.unrealized_pl)}
                             for p in poss if p.symbol not in SWING_SYMBOLS],
        "swing_positions": [{"symbol": p.symbol, "qty": f(p.qty), "value": f(p.market_value),
                             "pnl": f(p.unrealized_pl)} for p in poss if p.symbol in SWING_SYMBOLS],
        "claude_open_orders": [{"symbol": o.symbol, "side": o.side.value, "type": o.order_type.value,
                                "qty": f(o.qty), "limit": f(o.limit_price), "stop": f(o.stop_price),
                                "client_id": o.client_order_id}
                               for o in oo if o.symbol not in SWING_SYMBOLS],
        "this_run": results,
        "risk_x": X,
        "regime": dict(REG, halted_by_regime=regime_halt),
        "losers_today": losers_today() if clock.is_open else None,
        "goal_10d": goal10(),
        "limits": {"max_risk_per_trade": MAX_RISK_PER_TRADE, "max_open_risk": MAX_OPEN_RISK,
                   "daily_loss_stop": DAILY_LOSS_STOP, "max_losers_per_day": MAX_LOSERS_PER_DAY,
                   "last_entry_ny": "15:15", "flatten_ny": "15:35", "stale_price_max_min": STALE_MAX_MIN},
    }
    json.dump(status, open(os.path.join(STATE_DIR, "claude_status.json"), "w"), indent=1)
    json.dump(daily, open(daily_path, "w"), indent=1)

    with open(os.path.join(LOG_DIR, f"claude_{today}.md"), "a") as fh:
        fh.write("\n```\n" + "\n".join(lines) + "\n```\n")

    def money(x):
        return f"{'+' if x >= 0 else '-'}${abs(x):,.2f}"

    rows_c = "\n".join(f"| {p['symbol']} | {p['qty']:g} | {p['avg']:.2f} | {p['price']:.2f} | {money(p['pnl'])} |"
                       for p in status["claude_positions"]) or "| – | | | | |"
    rows_s = "\n".join(f"| {p['symbol']} | {p['qty']:.2f} | ${p['value']:,.0f} | {money(p['pnl'])} |"
                       for p in status["swing_positions"]) or "| – | | | |"
    days = "\n".join(f"| {d} | {money(v)} |" for d, v in sorted(daily.items(), reverse=True)[:15]) or "| – | |"
    readme = f"""# 📊 Trading bot scoreboard (PAPER)

_Last update: {status['updated_ny']} New York · market {'OPEN' if clock.is_open else 'closed'}_

| | P&L since start |
|---|---|
| **Whole account** (${equity:,.0f}) | **{money(total_pnl)}** |
| 🤖 Swing bot (50%) | {money(status['swing_pnl_total'])} |
| 🧠 Claude bot (50%) | {money(claude_total)} |
| Claude today | {money(status['claude_pnl_today'])}{'  ⛔ daily stop hit' if halted else ''} |
| Kill switch | {'⛔ ON – ' + KILL + ' (delete the KILL file to resume)' if KILL else 'off'} |
| Regime today (agent) | {REG['mode']} · size x{REG['size_mult']:.2f} · TREND-A {'on' if REG['plan_ok'] else 'OFF'}{' · FLAT' if REG['flatten'] else ''} |

## 🧠 Claude bot: open trades
| Stock | Shares (− = short) | Entry | Now | P&L |
|---|---|---|---|---|
{rows_c}

Waiting orders: {len(status['claude_open_orders'])}

## 🤖 Swing bot: holdings
| ETF | Shares | Value | P&L |
|---|---|---|---|
{rows_s}

## 🧠 Claude bot: day by day
| Day | P&L |
|---|---|
{days}

Honest audit (luck / martingale / t-stat): `logs/audit.md` · Swing live vs rules: `logs/swing_audit.md` · Details: `logs/` (every run) · Rules: `swing_v3.py`, `claude_bot.py` · Claude's ideas: `ideas/ideas.json`
"""
    open(os.path.join(ROOT, "README.md"), "w").write(readme)
    log("Status + README updated.")


if __name__ == "__main__":
    main()
