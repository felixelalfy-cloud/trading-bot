"""27 Nov 2026 - READ-ONLY check of the MOVER rule with real data: what would it have picked on a past day?"""
import os, sys, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mover_scan as ms
day = dt.date.fromisoformat(os.environ.get("DIAG_DAY", "2026-11-25"))
syms = ms.universe(); intra, daily = ms.fetch_yf(syms, day)
print(f"{day}: data for {len(intra)}/{len(syms)} stocks")
for slot in ms.SLOTS:
    c = ms.candidates(intra, daily, slot)[:6]
    news = ms.headlines(os.environ["ALPACA_KEY"], os.environ["ALPACA_SECRET"], [x["symbol"] for x in c],
                        dt.datetime.combine(day, dt.time(0), dt.timezone.utc) - dt.timedelta(hours=12)) if c else {}
    for x in c:
        print(f"  {slot} {x['side'].upper():4s} {x['symbol']:5s} {x['move']:+5.1f}% rvol {x['rvol']:4.1f} px {x['px']} stop {x['stop']} tgt {x['target']} | {news.get(x['symbol'], '-')[:80]}")
