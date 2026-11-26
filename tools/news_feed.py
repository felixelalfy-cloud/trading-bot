"""27 Nov 2026 - every bot run (~15 min): latest Alpaca/Benzinga headlines for the MOVER universe -> ideas/news.json.
Gives the hourly Claude market watch fresh news without waiting for web searches. Read-only, never trades."""
import os, json
from datetime import datetime, timedelta, timezone
from alpaca.data.historical.news import NewsClient
from alpaca.data.requests import NewsRequest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
syms = [s.strip() for s in open(os.path.join(ROOT, "tools", "mover_universe.txt")) if s.strip()]
nc = NewsClient(os.environ["ALPACA_KEY"], os.environ["ALPACA_SECRET"])
since = datetime.now(timezone.utc) - timedelta(hours=int(os.environ.get("NEWS_HOURS", "6")))
items, seen = [], set()
for i in range(0, len(syms), 50):
    res = nc.get_news(NewsRequest(symbols=",".join(syms[i:i + 50]), start=since, limit=50, sort="desc"))
    for n in (res.data.get("news", []) if hasattr(res, "data") else []):
        if n.id in seen: continue
        seen.add(n.id)
        items.append(dict(time_utc=n.created_at.strftime("%Y-%m-%d %H:%M"), symbols=[s for s in (n.symbols or []) if s in syms][:6],
                          headline=n.headline, source=n.source, url=n.url))
items.sort(key=lambda x: x["time_utc"], reverse=True)
json.dump({"updated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"), "hours": since.strftime("%H:%M"), "n": len(items),
           "news": items[:120]}, open(os.path.join(ROOT, "ideas", "news.json"), "w"), indent=1)
print(f"{len(items)} headlines since {since:%Y-%m-%d %H:%M} UTC")
for x in items[:8]: print(" ", x["time_utc"], ",".join(x["symbols"]), "|", x["headline"][:100])
