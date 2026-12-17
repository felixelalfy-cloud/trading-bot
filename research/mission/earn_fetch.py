"""17 Dec 2026 (worker, run N): historical US earnings releases with EPS, consensus and % surprise from the Nasdaq earnings
calendar API (per day) -> /tmp/claude-0/earn/<year>.csv (too big for the repo; summary only)."""
import json, os, time, urllib.request, pandas as pd
from concurrent.futures import ThreadPoolExecutor
def get(d):
    url = f'https://api.nasdaq.com/api/calendar/earnings?date={d}'
    for k in range(3):
        try:
            j = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/json'}), timeout=45))
            rows = ((j or {}).get('data') or {}).get('rows') or []
            return d, [dict(date=d, sym=r.get('symbol'), time=r.get('time'), eps=r.get('eps'), fc=r.get('epsForecast'), sp=r.get('surprise'),
                            mcap=r.get('marketCap'), n=r.get('noOfEsts')) for r in rows]
        except Exception: time.sleep(2)
    return d, None
os.makedirs('/tmp/claude-0/earn', exist_ok=True)
for y in range(2010, 2027):
    f = f'/tmp/claude-0/earn/{y}.csv'
    if os.path.exists(f): continue
    days = [d.strftime('%Y-%m-%d') for d in pd.bdate_range(f'{y}-01-01', min(f'{y}-12-31', '2026-12-16'))]
    with ThreadPoolExecutor(30) as ex: res = list(ex.map(get, days))
    pd.DataFrame([x for _, rs in res if rs for x in rs]).to_csv(f, index=False)
    print(y, 'failed', sum(r is None for _, r in res), flush=True)
