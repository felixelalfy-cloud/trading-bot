"""Upcoming earnings of the 107 PEAD paper names in the next N days (public data, yfinance) -> what the PEAD sleeve may trade."""
import json, sys, pandas as pd, yfinance as yf
from datetime import date, timedelta
N = int(sys.argv[1]) if len(sys.argv) > 1 else 10
syms = [s for st in json.load(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', 'brute', 'live_tomorrow.json')))['strategies'] if st['kind'] == 'pead' for s in st['symbols']]
today = date.today(); rows = []
for s in syms:
    try:
        e = yf.Ticker(s).get_earnings_dates(limit=6)
        if e is None or not len(e): e = yf.Ticker(s).get_earnings_dates(limit=6)   # 13 Dec: yfinance silent miss -> one retry
        for ts, r in (e.iterrows() if e is not None else []):
            ts = pd.Timestamp(ts).tz_convert('America/New_York')
            if today <= ts.date() <= today + timedelta(days=N):
                rows.append(dict(_ts=ts, sym=s, release_ny=ts.strftime('%a %d %b %H:%M'), when='after close' if ts.hour >= 12 else 'before open',
                                 reaction_day=(ts.date() + timedelta(days=1 if ts.hour >= 12 else 0)).strftime('%a %d %b'), eps_est=r.get('EPS Estimate')))
    except Exception as ex:
        pass
# 13 Dec 2026: per-name history from the research event files (2003-26): how often the rule fired and how those trades did
_here = __import__('os').path.dirname(__import__('os').path.abspath(__file__))
_ev = pd.concat([pd.read_csv(__import__('os').path.join(_here, f)) for f in ('pead_events.csv', 'pead_events_wide.csv')], ignore_index=True)
_ev['rule'] = (_ev.gap >= 5) & _ev.held.astype(bool) & (_ev.surprise > 0)
_hist = _ev.groupby('sym').apply(lambda g: pd.Series(dict(past_events=len(g), rule_fired=int(g.rule.sum()),
            fired_x40_avg=round(g.loc[g.rule, 'x40'].mean(), 1) if g.rule.any() else None)), include_groups=False)
for r in rows:
    h = _hist.loc[r['sym']] if r['sym'] in _hist.index else None
    r.update(past_events=None if h is None else int(h.past_events), rule_fired=None if h is None else int(h.rule_fired),
             fired_x40_avg_pct=None if h is None else h.fired_x40_avg)
D = pd.DataFrame(rows).sort_values('_ts').drop(columns='_ts') if rows else pd.DataFrame()   # 13 Dec: sort by time, not by weekday text
md = [f"# PEAD paper sleeve: earnings of the {len(syms)} names, {today} + {N} days\n",
      "Engine buys at 15:50 NY on the reaction day only if gap >= +5%, the gap holds, and EPS beats. (Reaction day after a Friday-evening release = Monday.)\n",
      "History columns (research event files 2003-26): past_events, rule_fired = how often the rule would have bought, fired_x40_avg_pct = avg 40-day excess vs SPY of those trades.\n",
      D.to_markdown(index=False) if len(D) else "None."]
open('research/mission/pead_week.md', 'w').write("\n".join(md)); print("\n".join(md))
