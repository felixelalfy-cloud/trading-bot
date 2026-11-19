# 18 Nov 2026 - market data for Felix's Trading HQ (runs on GitHub Actions, which has internet).
# Writes hq/market.csv, hq/news.csv and hq/replay.csv (1-minute bars of the last 5 sessions for the replay trainer).
import os, sys, urllib.request, xml.etree.ElementTree as ET
import pandas as pd
import yfinance as yf

OUT = sys.argv[1] if len(sys.argv) > 1 else "hq"
MODE = sys.argv[2] if len(sys.argv) > 2 else "all"  # "news" = market + news only (fast, for the news desk)
os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0"}

# market overview
MK = [("NQ=F", "Nasdaq 100 futures"), ("ES=F", "S&P 500 futures"), ("QQQ", "Nasdaq 100 ETF"), ("SPY", "S&P 500 ETF"),
      ("SMH", "Chip stocks ETF"), ("^VIX", "VIX (fear index)"), ("^TNX", "US 10-year yield"), ("GC=F", "Gold"),
      ("CL=F", "Oil (WTI)"), ("BTC-USD", "Bitcoin"), ("EURUSD=X", "EUR/USD")]
m = yf.download([a for a, _ in MK], period="3mo", interval="1d", progress=False, auto_adjust=True, group_by="ticker")
rows = []
for a, n in MK:
    try:
        c = m[a].Close.dropna()
        rows.append({"market": n, "ticker": a, "last": round(float(c.iloc[-1]), 2),
                     "day_pct": round(float(c.iloc[-1] / c.iloc[-2] - 1) * 100, 2),
                     "week_pct": round(float(c.iloc[-1] / c.iloc[-6] - 1) * 100, 2),
                     "month_pct": round(float(c.iloc[-1] / c.iloc[-21] - 1) * 100, 2)})
    except Exception:
        pass
# 19 Nov 2026: NQ key levels for the eval (in the NQ row): yesterday high/low/close, overnight high/low, gap,
# 30-min opening range (once 10:00 NY has passed). Times New York; refreshed whenever this script runs.
try:
    z = yf.download("NQ=F", period="5d", interval="5m", progress=False, prepost=True)
    if isinstance(z.columns, pd.MultiIndex):
        z.columns = z.columns.get_level_values(0)
    z = z.dropna(); z.index = z.index.tz_convert("America/New_York")
    rth = z.between_time("09:30", "15:55"); ds = sorted(set(rth.index.date))
    today = z.index[-1].date()
    pdays = [d for d in ds if d < today]
    if pdays:
        pg = rth[rth.index.date == pdays[-1]]
        lv = {"pdh": pg.High.max(), "pdl": pg.Low.min(), "pdc": pg.Close.iloc[-1]}
        on = z[(z.index > pg.index[-1]) & ((z.index.date < today) | (z.index.strftime("%H:%M") < "09:30"))]
        if len(on): lv.update(onh=on.High.max(), onl=on.Low.min())
        tg = rth[rth.index.date == today]
        if len(tg):
            lv["open"] = tg.Open.iloc[0]; lv["gap"] = tg.Open.iloc[0] - lv["pdc"]
            orr = tg[tg.index.strftime("%H:%M") < "10:00"]
            if z.index[-1].strftime("%H:%M") >= "10:00" or z.index[-1].date() > today:
                lv.update(orh=orr.High.max(), orl=orr.Low.min())
        lv["nq_last"] = z.Close.iloc[-1]; lv["levels_at_ny"] = z.index[-1].strftime("%Y-%m-%d %H:%M")
        for r in rows:
            if r["ticker"] == "NQ=F":
                r.update({k: (round(float(v), 2) if not isinstance(v, str) else v) for k, v in lv.items()})
except Exception as e:
    print("levels failed:", e)
pd.DataFrame(rows).to_csv(os.path.join(OUT, "market.csv"), index=False)

# news headlines (Yahoo Finance RSS) for the index ETFs and the big movers of the AI trade
news, seen = [], set()
for s in ["^IXIC", "^GSPC", "QQQ", "SPY", "NVDA", "MSFT", "AAPL", "TSLA", "AMZN", "META", "GOOGL", "AMD", "AVGO", "TSM", "PLTR", "CRM"]:
    try:
        t = urllib.request.urlopen(urllib.request.Request(
            f"https://feeds.finance.yahoo.com/rss/2.0/headline?s={s}&region=US&lang=en-US", headers=UA), timeout=20).read()
        for it in list(ET.fromstring(t).iter("item"))[:4]:
            ti = (it.findtext("title") or "").strip()
            li = (it.findtext("link") or "").strip()
            ts = pd.to_datetime(it.findtext("pubDate") or "", utc=True, errors="coerce")
            if ti and ti not in seen and li.startswith("https://"):
                seen.add(ti)
                news.append({"time_utc": "" if ts is pd.NaT else ts.strftime("%Y-%m-%d %H:%M"), "ticker": s.replace("^IXIC", "Nasdaq"),
                             "headline": ti[:160], "link": li})
    except Exception:
        pass
news.sort(key=lambda r: r["time_utc"], reverse=True)
pd.DataFrame(news[:60], columns=["time_utc", "ticker", "headline", "link"]).to_csv(os.path.join(OUT, "news.csv"), index=False)

if MODE == "news":
    print(f"OK hq_fetch news-mode market {len(rows)} news {len(news[:60])}")
    sys.exit(0)

# replay data: 1-minute bars, regular session only, New York time
rep = []
for s in ["NQ=F", "QQQ", "SPY", "NVDA", "TSLA"]:
    try:
        d = yf.download(s, period="7d", interval="1m", progress=False, auto_adjust=False, prepost=False)
        if isinstance(d.columns, pd.MultiIndex):
            d.columns = d.columns.get_level_values(0)
        d = d.dropna()
        d.index = d.index.tz_convert("America/New_York")
        d = d.between_time("09:30", "15:59")
        days = sorted(set(d.index.date))[-5:]
        for ts, r in d[[x in days for x in d.index.date]].iterrows():
            rep.append({"symbol": s.replace("NQ=F", "NQ"), "date": ts.strftime("%Y-%m-%d"), "time_ny": ts.strftime("%H:%M"),
                        "open": round(float(r.Open), 2), "high": round(float(r.High), 2), "low": round(float(r.Low), 2),
                        "close": round(float(r.Close), 2), "volume": int(r.Volume)})
    except Exception as e:
        print("replay", s, "failed:", e)
# 19 Nov 2026: plus 5-minute bars of the last ~60 days (tf=5) for the Trainer's strategy tester and long replays.
for r in rep:
    r["tf"] = 1
for s in ["NQ=F", "QQQ", "SPY", "NVDA", "TSLA"]:
    try:
        d = yf.download(s, period="60d", interval="5m", progress=False, auto_adjust=False, prepost=False)
        if isinstance(d.columns, pd.MultiIndex):
            d.columns = d.columns.get_level_values(0)
        d = d.dropna(); d.index = d.index.tz_convert("America/New_York"); d = d.between_time("09:30", "15:55")
        for ts, r in d.iterrows():
            rep.append({"symbol": s.replace("NQ=F", "NQ"), "date": ts.strftime("%Y-%m-%d"), "time_ny": ts.strftime("%H:%M"),
                        "open": round(float(r.Open), 2), "high": round(float(r.High), 2), "low": round(float(r.Low), 2),
                        "close": round(float(r.Close), 2), "volume": int(r.Volume), "tf": 5})
    except Exception as e:
        print("replay5", s, "failed:", e)
nq5 = {r["date"] for r in rep if r["tf"] == 5 and r["symbol"] == "NQ"}
rep = [r for r in rep if r["tf"] == 1 or r["date"] in nq5]  # same day list for every symbol (NQ=F 5-min history is shorter)
pd.DataFrame(rep, columns=["symbol", "date", "time_ny", "open", "high", "low", "close", "volume", "tf"]).to_csv(os.path.join(OUT, "replay.csv"), index=False)
print(f"OK hq_fetch market {len(rows)} news {len(news[:60])} replay {len(rep)} bars")
