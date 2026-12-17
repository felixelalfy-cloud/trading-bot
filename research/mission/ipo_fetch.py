"""17 Dec 2026 (worker, run N): fetch priced US IPOs per month from the Nasdaq IPO calendar API -> ipo_priced.csv (public data)."""
import json, time, urllib.request, pandas as pd
from concurrent.futures import ThreadPoolExecutor
def get(ym):
    url = f'https://api.nasdaq.com/api/ipo/calendar?date={ym}'
    for k in range(3):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/json'}), timeout=12))
            return ym, (((d or {}).get('data') or {}).get('priced') or {}).get('rows') or []
        except Exception: time.sleep(1)
    return ym, None
months = [f'{y}-{m:02d}' for y in range(2008, 2027) for m in range(1, 13)]
with ThreadPoolExecutor(8) as ex: res = list(ex.map(get, months))
rows = [r for _, rs in res if rs for r in rs]
print('failed months', [ym for ym, rs in res if rs is None])
D = pd.DataFrame(rows); D.to_csv('ipo_priced.csv', index=False); print(len(D), D.pricedDate.str[-4:].value_counts().sort_index().to_dict())
