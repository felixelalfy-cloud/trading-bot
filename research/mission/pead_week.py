"""Upcoming earnings of the 107 PEAD paper names in the next N days (public data, yfinance) -> what the PEAD sleeve may trade."""
import json, sys, pandas as pd, yfinance as yf
from datetime import date, timedelta
N = int(sys.argv[1]) if len(sys.argv) > 1 else 10
syms = [s for st in json.load(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', 'brute', 'live_tomorrow.json')))['strategies'] if st['kind'] == 'pead' for s in st['symbols']]
today = date.today(); rows = []
for s in syms:
    try:
        e = yf.Ticker(s).get_earnings_dates(limit=6)
        for ts, r in (e.iterrows() if e is not None else []):
            ts = pd.Timestamp(ts).tz_convert('America/New_York')
            if today <= ts.date() <= today + timedelta(days=N):
                rows.append(dict(sym=s, release_ny=ts.strftime('%a %d %b %H:%M'), when='after close' if ts.hour >= 12 else 'before open',
                                 reaction_day=(ts.date() + timedelta(days=1 if ts.hour >= 12 else 0)).strftime('%a %d %b'), eps_est=r.get('EPS Estimate')))
    except Exception as ex:
        pass
D = pd.DataFrame(rows).sort_values('release_ny') if rows else pd.DataFrame()
md = [f"# PEAD paper sleeve: earnings of the {len(syms)} names, {today} + {N} days\n",
      "Engine buys at 15:50 NY on the reaction day only if gap >= +5%, the gap holds, and EPS beats. (Reaction day after a Friday-evening release = Monday.)\n",
      D.to_markdown(index=False) if len(D) else "None."]
open('research/mission/pead_week.md', 'w').write("\n".join(md)); print("\n".join(md))
