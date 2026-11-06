"""Prediction-market odds that can move Nasdaq/NQ (added 6 Nov 2026).
Pulls open markets from Polymarket (gamma API) and Kalshi (public trade API), keeps the ones whose title matches
market-moving topics (Fed/rates, inflation, recession, tariffs/trade, AI/chips/data centers, regulation, elections/
Congress, shutdown, big-tech names, Musk/Tesla), and prints the biggest by volume with the YES probability.
Usage: python tools/prediction_markets.py [extra keyword ...]   -> JSON on stdout (top ~25)."""
import json, re, sys, urllib.request

KW = ["fed ", "fomc", "rate cut", "interest rate", "inflation", "cpi", "recession", "gdp", "tariff", "trade deal", "china",
      "export control", "ai ", "artificial intelligence", "chip", "semiconductor", "nvidia", "data center", "datacenter",
      "regulat", "antitrust", "congress", "senate", "house", "election", "shutdown", "debt ceiling", "musk", "tesla",
      "spacex", "apple", "microsoft", "google", "alphabet", "meta", "amazon", "nasdaq", "s&p", "stock market", "trump",
      "powell", "treasury", "oil", "war", "taiwan", "sanction"] + [k.lower() for k in sys.argv[1:]]
rx = re.compile("|".join(re.escape(k) for k in KW), re.I)

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "trading-research-bot"})
    return json.load(urllib.request.urlopen(req, timeout=20))

out = []
try:
    for off in (0, 500):
        for m in get(f"https://gamma-api.polymarket.com/markets?active=true&closed=false&limit=500&offset={off}&order=volume24hr&ascending=false"):
            q = m.get("question", "")
            if not rx.search(q): continue
            try: p = float(json.loads(m.get("outcomePrices", "[]"))[0])
            except Exception: p = None
            out.append(dict(src="polymarket", q=q, yes=p, vol24h=float(m.get("volume24hr") or 0), end=str(m.get("endDate", ""))[:10]))
except Exception as e:
    out.append(dict(src="polymarket", error=str(e)[:120]))
try:
    cur = ""
    for _ in range(4):
        d = get("https://api.elections.kalshi.com/trade-api/v2/events?status=open&limit=200&with_nested_markets=true" + (f"&cursor={cur}" if cur else ""))
        for ev in d.get("events", []):
            t = ev.get("title", "")
            if not rx.search(t + " " + ev.get("category", "")): continue
            for m in ev.get("markets", [])[:3]:
                last = m.get("last_price") or m.get("yes_bid")
                out.append(dict(src="kalshi", q=f"{t} | {m.get('yes_sub_title') or m.get('subtitle') or ''}".strip(" |"),
                                yes=(last / 100 if last is not None else None), vol24h=float(m.get("volume_24h") or 0),
                                end=str(m.get("close_time", ""))[:10]))
        cur = d.get("cursor")
        if not cur: break
except Exception as e:
    out.append(dict(src="kalshi", error=str(e)[:120]))
ok = sorted([o for o in out if "error" not in o], key=lambda o: -o["vol24h"])[:25]
print(json.dumps(ok + [o for o in out if "error" in o], indent=1))
