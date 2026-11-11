"""Radar refresh: builds the CSV files behind Felix's two dashboards (stock scanner + eval radar). No orders, no keys.
Usage: python3 tools/radar_refresh.py OUTDIR   -> scan.csv spark.csv market.csv news.csv congress.csv today.csv
Data: Yahoo Finance (yfinance + headline RSS), US House clerk disclosure index. Daily bars = last finished session."""
import sys, os, io, csv, zipfile, datetime, urllib.request, xml.etree.ElementTree as ET
import numpy as np, pandas as pd, yfinance as yf
OUT = sys.argv[1] if len(sys.argv) > 1 else "radar_out"; os.makedirs(OUT, exist_ok=True)
UNI = ("NVDA AMD AVGO TSLA AAPL MSFT GOOGL AMZN META NFLX PLTR MU INTC QCOM AMAT MRVL SMCI COIN MSTR UBER ABNB CRM ADBE ORCL JPM BAC XOM CVX LLY UNH "
       "WMT COST DIS BA NKE SHOP SNOW CRWD PANW ARM TSM ASML LRCX KLAC TXN ADI NOW INTU IBM CSCO DELL HPQ ANET NET DDOG ZS MDB TEAM WDAY "
       "PYPL HOOD SOFI V MA AXP GS MS C WFC SCHW BLK KO PEP MCD SBUX CMG HD LOW TGT PG JNJ PFE MRK ABBV TMO ISRG GILD AMGN "
       "CAT DE GE HON LMT RTX UPS FDX F GM RIVN OXY COP SLB T VZ TMUS CMCSA SPOT RBLX DKNG ROKU PDD BABA").split()
UA = {"User-Agent": "Mozilla/5.0 (radar_refresh; felixelalfy-cloud/trading-bot)"}
def w(name, head, rows):
    with open(os.path.join(OUT, name), "w", newline="") as f: c = csv.writer(f); c.writerow(head); c.writerows(rows)
def rsi(c, n=14):
    d = c.diff(); up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn)
d = yf.download(UNI, period="1y", interval="1d", progress=False, auto_adjust=True, group_by="ticker", threads=True)
rows, spark = [], []
for s in UNI:
    try: x = d[s].dropna()
    except KeyError: continue
    if len(x) < 60: continue
    c, h, l, v = x.Close, x.High, x.Low, x.Volume; last = float(c.iloc[-1]); day = str(x.index[-1].date())
    r = float(rsi(c).iloc[-1]); vr = float(v.iloc[-1] / v.iloc[-21:-1].mean()); ma20, ma50 = float(c.iloc[-20:].mean()), float(c.iloc[-50:].mean())
    tr = pd.concat([h - l, (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1); atr = float(tr.iloc[-14:].mean() / last * 100)
    gap = float(x.Open.iloc[-1] / c.iloc[-2] - 1) * 100; pc = lambda n: float(last / c.iloc[-1 - n] - 1) * 100
    tags = []
    if last >= h.iloc[-21:-1].max(): tags.append("20-day high")
    if last <= l.iloc[-21:-1].min(): tags.append("20-day low")
    if r < 30: tags.append("oversold")
    if r > 70: tags.append("overbought")
    if vr >= 2: tags.append("volume spike")
    if abs(gap) >= 2: tags.append("gap up" if gap > 0 else "gap down")
    if c.iloc[-2] < c.iloc[-51:-1].mean() <= last or (c.iloc[-2] < ma50 <= last): tags.append("back above 50-day avg")
    if c.iloc[-2] > c.iloc[-51:-1].mean() >= last: tags.append("fell below 50-day avg")
    rows.append([s, " + ".join(tags), round(last, 2), round(pc(1), 2), round(pc(5), 2), round(pc(20), 2), round(r, 1), round(vr, 2), round(gap, 2),
                 round(atr, 2), round((last / ma50 - 1) * 100, 1), round((last / float(h.max()) - 1) * 100, 1), day])
    spark += [[s, str(i.date()), round(float(p), 2)] for i, p in c.iloc[-60:].items()]
rows.sort(key=lambda z: -abs(z[3]))
w("scan.csv", ["symbol", "setup", "close", "day_pct", "week_pct", "month_pct", "rsi", "volume_x", "gap_pct", "atr_pct", "vs_50d_pct", "vs_52w_high_pct", "session"], rows)
w("spark.csv", ["symbol", "date", "close"], spark)
MK = [("NQ=F", "Nasdaq 100 futures"), ("ES=F", "S&P 500 futures"), ("QQQ", "Nasdaq 100 ETF"), ("SPY", "S&P 500 ETF"), ("IWM", "Small caps ETF"), ("SMH", "Chip stocks ETF"),
      ("^VIX", "VIX (fear index)"), ("^TNX", "US 10-year yield"), ("GC=F", "Gold"), ("CL=F", "Oil (WTI)"), ("BTC-USD", "Bitcoin"), ("EURUSD=X", "EUR/USD")]
m = yf.download([a for a, _ in MK], period="3mo", interval="1d", progress=False, auto_adjust=True, group_by="ticker")
mk = []
for a, n in MK:
    try: c = m[a].Close.dropna(); mk.append([n, a, round(float(c.iloc[-1]), 2), round(float(c.iloc[-1] / c.iloc[-2] - 1) * 100, 2), round(float(c.iloc[-1] / c.iloc[-6] - 1) * 100, 2), round(float(c.iloc[-1] / c.iloc[-21] - 1) * 100, 2)])
    except Exception: pass
w("market.csv", ["market", "ticker", "last", "day_pct", "week_pct", "month_pct"], mk)
news, seen = [], set()
for s in [r[0] for r in rows if r[1]][:10]:
    try:
        t = urllib.request.urlopen(urllib.request.Request(f"https://feeds.finance.yahoo.com/rss/2.0/headline?s={s}&region=US&lang=en-US", headers=UA), timeout=20).read()
        for it in list(ET.fromstring(t).iter("item"))[:3]:
            ti, li, pd_ = (it.findtext("title") or "").strip(), (it.findtext("link") or "").strip(), it.findtext("pubDate") or ""
            if ti and ti not in seen and li.startswith("https://"):
                seen.add(ti); ts = pd.to_datetime(pd_, utc=True, errors="coerce"); news.append([str(ts)[:16] if ts is not pd.NaT else "", s, ti[:150], li])
    except Exception: pass
news.sort(reverse=True); w("news.csv", ["time_utc", "ticker", "headline", "link"], news[:20])
cong = []
try:
    y = datetime.date.today().year
    z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(urllib.request.Request(f"https://disclosures-clerk.house.gov/public_disc/financial-pdfs/{y}FD.zip", headers=UA), timeout=60).read()))
    root = ET.fromstring(z.read(f"{y}FD.xml"))
    for mbr in root.iter("Member"):
        if (mbr.findtext("FilingType") or "") != "P": continue
        fd = pd.to_datetime(mbr.findtext("FilingDate"), errors="coerce")
        if fd is pd.NaT: continue
        cong.append([str(fd.date()), f"{mbr.findtext('First') or ''} {mbr.findtext('Last') or ''}".strip(), mbr.findtext("StateDst") or "",
                     f"https://disclosures-clerk.house.gov/public_disc/ptr-pdfs/{y}/{mbr.findtext('DocID')}.pdf"])
    cong.sort(reverse=True)
except Exception as e: print("congress failed:", e)
w("congress.csv", ["filed", "member", "district", "report"], cong[:25])
# today's eval order values (plan v3s): stop = 0.25 x average RTH range of the last 10 sessions; size = floor(750 / (stop x $2))
try:
    q = yf.download("NQ=F", period="30d", interval="5m", progress=False, auto_adjust=False); q.columns = [c[0] for c in q.columns]; q.index = q.index.tz_convert("America/New_York")
    rth = q.between_time("09:30", "15:55"); dd = {k: g for k, g in rth.groupby(rth.index.date) if len(g) >= 70}; D = sorted(dd)[-10:]
    stop = 0.25 * float(np.mean([dd[k].High.max() - dd[k].Low.min() for k in D]))
    w("today.csv", ["date", "stop_points", "stop_ticks", "mnq", "target_a_ticks", "target_b_ticks", "pass_10d_pct", "pass_21d_pct", "coin_21d_pct", "payout_pct", "trend_a_r", "trend11_r"],
      [[str(datetime.date.today()), round(stop), round(stop * 4), int(750 // (stop * 2)), round(stop * 8), round(stop * 12), 26.4, 37.5, 29.1, 11, 0.175, 0.044]])
except Exception as e: print("today failed:", e)
hits = [r for r in rows if r[1]]
print(f"OK scan {len(rows)} stocks, {len(hits)} with a setup, session {rows[0][-1] if rows else '?'} | news {len(news[:20])} | congress {len(cong[:25])} | market {len(mk)}")
print("TOP:", "; ".join(f"{r[0]} {r[3]:+.1f}% ({r[1]})" for r in hits[:5]))
