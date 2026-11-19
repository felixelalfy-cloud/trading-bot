"""Rule-based trade candidates for the Claude bot (market watch). Prints JSON.
Setups (tested 4 Nov 2026; all near zero edge after costs, so they are DATA COLLECTION trades at small risk):
  weak_S     short a stock >=3% weaker than QQQ (vs prev close / QQQ vs open) and below VWAP.  Last 60d (5m): +0.08R, t 2.4.
             2y hourly: ~0 after bias correction. Best at 11:30-14:30.
  gapfade_S  gap up >=2%, now below the open and below VWAP -> short. 2y hourly: best setup (~0). Last 60d: negative. Before 10:45.
  gapfade_L  gap down >=2%, now above the open and above VWAP -> long (the PLTR/SHOP 3 Nov case). Before 10:45.
  news_movers (19 Nov 2026): stock moved >=4% vs prev close AND >=3% vs QQQ AND has a headline in the last 24h, and price is
             on the same side of VWAP as the move -> trade WITH the move (tag [newsreact]). Live so far: [news]/[newsreact]
             4 of 5 filled winners, +4.6R. Small sample -> keep risk normal (full size per tag_policy), max 2 per day.
Stops 0.5x ATR14 (daily), target 2R, flat by 15:35. Data: yfinance 5m, ~15 min delayed.
usage: python3 tools/setup_scan.py
"""
import json, re, os, warnings; warnings.filterwarnings("ignore")
import yfinance as yf, pandas as pd, numpy as np
src = open(os.path.join(os.path.dirname(__file__), "screener.py")).read()
U = re.search(r'U="([^"]+)"', src).group(1).split()
d = yf.download(U + ["QQQ"], period="2d", interval="5m", group_by="ticker", progress=False, threads=True)
dd = yf.download(U, period="2mo", interval="1d", group_by="ticker", progress=False, threads=True)
q = d["QQQ"].dropna(); q.index = q.index.tz_convert("America/New_York"); day = q.index[-1].date()
qt = q[q.index.date == day]; qchg = (qt.Close.iloc[-1] / qt.Open.iloc[0] - 1) * 100
now = qt.index[-1].strftime("%H:%M")
out = []
for t in U:
    try:
        x = d[t].dropna(); x.index = x.index.tz_convert("America/New_York"); g = x[x.index.date == day]
        D = dd[t].dropna(); prev = D[D.index.date < day]
        if len(g) < 3 or len(prev) < 15: continue
        pc = prev.Close.iloc[-1]; atr = float((prev.High - prev.Low).iloc[-14:].mean())
        op = g.Open.iloc[0]; last = g.Close.iloc[-1]
        tp = (g.High + g.Low + g.Close) / 3; vw = float((tp * g.Volume).sum() / max(g.Volume.sum(), 1))
        gap = (op / pc - 1) * 100; chg = (last / pc - 1) * 100; rs = chg - qchg
        if last < 10: continue
        cands = []
        if rs <= -3 and last < vw: cands.append(("weak_S", -1, -rs))
        if now <= "10:45" and gap >= 2 and last < op and last < vw: cands.append(("gapfade_S", -1, gap))
        if now <= "10:45" and gap <= -2 and last > op and last > vw: cands.append(("gapfade_L", 1, -gap))
        for name, side, score in cands:
            R = 0.5 * atr
            out.append(dict(setup=name, symbol=t, side="buy" if side > 0 else "sell", price=round(last, 2),
                            stop=round(last - side * R, 2), target=round(last + side * 2 * R, 2),
                            gap=round(gap, 2), chg=round(chg, 2), rs_vs_qqq=round(rs, 2), vwap=round(vw, 2),
                            atr14=round(atr, 2), score=round(score, 2)))
    except Exception:
        pass
out.sort(key=lambda c: -c["score"])
# news movers: big move + relative strength + a fresh headline
def headlines(t, hours=24):
    res = []
    try:
        for n in (yf.Ticker(t).news or [])[:10]:
            c = n.get("content", n)
            title = c.get("title") or n.get("title")
            ts = c.get("pubDate") or c.get("providerPublishTime") or n.get("providerPublishTime")
            ts = pd.Timestamp(ts, unit="s", tz="UTC") if isinstance(ts, (int, float)) else pd.Timestamp(ts)
            if ts.tzinfo is None: ts = ts.tz_localize("UTC")
            if title and pd.Timestamp.now(tz="UTC") - ts <= pd.Timedelta(hours=hours):
                res.append(dict(title=title[:140], at=ts.tz_convert("America/New_York").strftime("%m-%d %H:%M")))
    except Exception:
        pass
    return res
movers = []
for t in U:
    try:
        x = d[t].dropna(); x.index = x.index.tz_convert("America/New_York"); g = x[x.index.date == day]
        D = dd[t].dropna(); prev = D[D.index.date < day]
        if len(g) < 3 or len(prev) < 15: continue
        pc = prev.Close.iloc[-1]; atr = float((prev.High - prev.Low).iloc[-14:].mean()); last = g.Close.iloc[-1]
        tp = (g.High + g.Low + g.Close) / 3; vw = float((tp * g.Volume).sum() / max(g.Volume.sum(), 1))
        chg = (last / pc - 1) * 100; rs = chg - qchg
        if last < 10 or abs(chg) < 4 or abs(rs) < 3: continue
        side = 1 if chg > 0 else -1
        if (last - vw) * side <= 0: continue          # must hold the move (above VWAP for longs, below for shorts)
        h = headlines(t)
        if not h: continue
        R = max(0.5 * atr, abs(last - vw) + 0.2 * atr)
        movers.append(dict(setup="news_mover", tag="[newsreact]", symbol=t, side="buy" if side > 0 else "sell",
                           price=round(last, 2), stop=round(last - side * R, 2), target=round(last + side * 2 * R, 2),
                           chg=round(chg, 2), rs_vs_qqq=round(rs, 2), vwap=round(vw, 2), atr14=round(atr, 2),
                           headlines=h[:3], score=round(abs(rs), 2)))
    except Exception:
        pass
movers.sort(key=lambda c: -c["score"])
print(json.dumps(dict(as_of=f"{day} {now} NY (data ~15 min delayed)", qqq_chg_from_open=round(qchg, 2),
                      n=len(out), candidates=out[:8], news_movers=movers[:5],
                      news_rule="news_movers: read the headline; trade only if the news explains the move and is not already reversing; max 2 per day; tag the reason [newsreact]"), indent=1))
