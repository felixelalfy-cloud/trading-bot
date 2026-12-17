"""17 Dec 2026 (run H): open item 'do pre-open reporters show the EPS surprise on Yahoo by 15:00 NY?' (the engine decides at 15:50
and re-fetches today's releases that still lack a surprise). Run this any time on a weekday; it appends one line per reporter to
research/mission/pead_preopen_check.md: NY time of the check, release time, and whether Surprise(%) is filled.
Usage: python research/mission/pead_preopen_check.py [YYYY-MM-DD]   (default: today in New York)"""
import sys, os, json
from datetime import datetime, date
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import pead
NY = ZoneInfo('America/New_York')
now = datetime.now(NY)
day = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else now.date()
cfg = json.load(open(os.path.join(ROOT, 'research/brute/live_tomorrow.json')))
syms = sorted({s for st in cfg['strategies'] if st['kind'] == 'pead' for s in st['symbols']})
rel = pead.load_releases(syms, day, log=lambda *a: None, lookback_days=0)
lines = []
for s, rows in sorted(rel.items()):
    for ts, sp in rows:
        if ts.date() != day: continue
        kind = 'pre-open' if ts.hour < 12 else 'after-close'
        lines.append(f'| {now:%Y-%m-%d %H:%M} NY | {s} | {ts:%H:%M} {kind} | {"%+.2f%%" % sp if sp is not None else "MISSING"} |')
p = os.path.join(HERE, 'pead_preopen_check.md')
if not os.path.exists(p):
    open(p, 'w').write('# PEAD: is the EPS surprise on Yahoo in time? (check log)\n\nEngine decides at 15:50 NY. Pre-open reporters should show a surprise by then.\n\n| checked | sym | release | surprise |\n|---|---|---|---|\n')
open(p, 'a').write('\n'.join(lines) + ('\n' if lines else ''))
print('\n'.join(lines) or f'no PEAD-universe releases on {day}')
