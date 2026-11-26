"""27 Nov 2026 - MOVER rule: the setup behind Claude's best live idea trades, run in code on ~155 liquid stocks.

At 09:55 / 10:55 / 11:55 / 12:55 NY (each slot once a day, run may start up to 30 min late):
  candidate = |price / yesterday's close - 1| >= 4%  AND  volume so far >= 2x a normal day's pace (news proxy)
              AND price on the move's side of today's VWAP
  side      = WITH the move (fading it lost: -0.22R/trade in the same test)
  stop      = VWAP -/+ 0.2 x ATR(14)   (0.3%..8% from price),  target 2R, bot's breakeven/trailing management, flat 15:35
  ranked by rvol x |move|, max 6 entries a day.
Backtest 156 stocks, 5-min bars, ~40 days to 25 Nov 2026, 0.02% slippage each side:
  213 trades, +0.087R/trade (t=1.29), both halves positive (+5.0R / +13.5R), 56% green days. Fade version: -0.22R.
  NOT statistically proven (needs t>=2) -> forward-tracked by tools/audit.py and logs/trades.csv (tag [mover]).
Headlines (Alpaca news, free with the paper keys) are attached to the reason for the log and the hourly Claude watch;
they do not filter (no evidence yet that they help).
"""
import os, json
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLOTS = ("09:55", "10:55", "11:55", "12:55")
SLOT_WINDOW_MIN = 30
MIN_MOVE, MIN_RVOL, STOP_ATR_BUF, TGT_R, MAX_PER_DAY = 0.04, 2.0, 0.2, 2.0, 6
RISK_PCT = 0.004   # 0.4% of account equity per trade


def universe():
    return [s.strip() for s in open(os.path.join(ROOT, "tools", "mover_universe.txt")) if s.strip()]


def due_slot(now_hm, done):
    """First slot whose window [T, T+30min) contains now and that has not run today, else None."""
    h, m = map(int, now_hm.split(":")); now_min = h * 60 + m
    for t in SLOTS:
        th, tm = map(int, t.split(":")); t0 = th * 60 + tm
        if t0 <= now_min < t0 + SLOT_WINDOW_MIN and t not in done:
            return t
    return None


def candidates(intraday, daily, cutoff_hm):
    """intraday: {sym: today's 5-min bars (open/high/low/close/volume, NY index)}; daily: {sym: DataFrame with
    prev_close, atr, avg_vol for today}. Uses only bars that START before cutoff (= finished bars). Returns ranked list."""
    out = []
    for s, g in intraday.items():
        d = daily.get(s)
        if g is None or d is None or len(g) == 0:
            continue
        pc, atr, av = float(d["prev_close"]), float(d["atr"]), float(d["avg_vol"])
        if not (pc > 5 and atr > 0 and av > 0):
            continue
        pre = g[g.index.strftime("%H:%M") < cutoff_hm]
        if len(pre) < 3:
            continue
        px = float(pre["close"].iloc[-1]); mv = px / pc - 1
        tp = (pre["high"] + pre["low"] + pre["close"]) / 3
        vwap = float((tp * pre["volume"]).sum() / max(float(pre["volume"].sum()), 1.0))
        rv = float(pre["volume"].sum()) / (av * len(pre) * 5 / 390)
        if abs(mv) < MIN_MOVE or rv < MIN_RVOL:
            continue
        long = mv > 0
        if (long and px <= vwap) or (not long and px >= vwap):
            continue
        stop = vwap - STOP_ATR_BUF * atr if long else vwap + STOP_ATR_BUF * atr
        dist = abs(px - stop) / px
        if dist < 0.003 or dist > 0.08:
            continue
        tgt = px + TGT_R * abs(px - stop) if long else px - TGT_R * abs(px - stop)
        out.append(dict(symbol=s, side="buy" if long else "sell", px=round(px, 2), stop=round(stop, 2),
                        target=round(tgt, 2), move=round(mv * 100, 1), rvol=round(rv, 1), vwap=round(vwap, 2),
                        score=rv * abs(mv)))
    return sorted(out, key=lambda c: -c["score"])


def fetch_yf(syms, today):
    """Today's 5-min bars + daily stats from yfinance (consolidated volume, same source as the backtest)."""
    import yfinance as yf
    intra, daily = {}, {}
    x = yf.download(syms, period="5d", interval="5m", progress=False, auto_adjust=False, group_by="ticker", threads=True, prepost=False)
    d = yf.download(syms, period="3mo", interval="1d", progress=False, auto_adjust=False, group_by="ticker", threads=True)
    for s in syms:
        try:
            g = x[s].dropna(how="all"); g.index = g.index.tz_convert("America/New_York")
            g = g[[i.date() == today for i in g.index]]; g.columns = [c.lower() for c in g.columns]
            dd = d[s].dropna(how="all"); dd.index = pd.to_datetime(dd.index).date; dd = dd[dd.index < today]
            if len(g) == 0 or len(dd) < 21:
                continue
            tr = pd.concat([dd.High - dd.Low, (dd.High - dd.Close.shift()).abs(), (dd.Low - dd.Close.shift()).abs()], axis=1).max(axis=1)
            intra[s] = g[["open", "high", "low", "close", "volume"]]
            daily[s] = dict(prev_close=float(dd.Close.iloc[-1]), atr=float(tr.tail(14).mean()), avg_vol=float(dd.Volume.tail(20).mean()))
        except Exception:
            continue
    return intra, daily


def headlines(key, secret, syms, since):
    """{sym: latest headline} from Alpaca news (Benzinga feed, free). Never raises."""
    try:
        from alpaca.data.historical.news import NewsClient
        from alpaca.data.requests import NewsRequest
        nc = NewsClient(key, secret)
        res = nc.get_news(NewsRequest(symbols=",".join(syms), start=since, limit=50, sort="desc"))
        items = res.data.get("news", []) if hasattr(res, "data") else []
        out = {}
        for n in items:
            for s in getattr(n, "symbols", []) or []:
                if s in syms and s not in out:
                    out[s] = str(getattr(n, "headline", ""))[:110]
        return out
    except Exception:
        return {}
