"""17 Dec 2026 (worker, run N): US economic releases with consensus + actual from the Nasdaq economic calendar API -> econ_us.csv."""
import json, time, urllib.request, pandas as pd
from concurrent.futures import ThreadPoolExecutor
def get(d):
    url = f'https://api.nasdaq.com/api/calendar/economicevents?date={d}'
    for k in range(3):
        try:
            j = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/json'}), timeout=12))
            rows = ((j or {}).get('data') or {}).get('rows') or []
            return d, [dict(date=d, gmt=r.get('gmt'), event=r.get('eventName'), actual=r.get('actual'), consensus=r.get('consensus'), previous=r.get('previous'))
                       for r in rows if r.get('country') == 'United States']
        except Exception: time.sleep(1)
    return d, None
import os, sys
os.makedirs('/tmp/claude-0/econ', exist_ok=True)
for y in range(2010, 2027):
    f = f'/tmp/claude-0/econ/{y}.csv'
    if os.path.exists(f): continue
    days = [d.strftime('%Y-%m-%d') for d in pd.bdate_range(f'{y}-01-01', min(f'{y}-12-31', '2026-12-16'))]
    with ThreadPoolExecutor(12) as ex: res = list(ex.map(get, days))
    pd.DataFrame([x for _, rs in res if rs for x in rs]).to_csv(f, index=False)
    print(y, 'failed', sum(r is None for _, r in res), flush=True)
D = pd.concat([pd.read_csv(f'/tmp/claude-0/econ/{y}.csv') for y in range(2010, 2027)])
D.to_csv('econ_us.csv', index=False); print(len(D))
