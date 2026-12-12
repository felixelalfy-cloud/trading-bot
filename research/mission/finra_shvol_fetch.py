"""FINRA daily short-sale volume (Reg SHO, consolidated CNMS files, cdn.finra.org, from Aug 2018) for a fixed symbol list
(12 Dec 2026, worker). Keeps Date, Symbol, ShortVolume, TotalVolume. Output /tmp/claude-0/finra_shvol.csv.gz (not committed)."""
import io, sys, json, requests, pandas as pd
from concurrent.futures import ThreadPoolExecutor
cfg = json.load(open('../brute/live_tomorrow.json'))
U = set([x for st in cfg['strategies'] if st['kind'] == 'pead' for x in st['symbols']] + open('pead_third_lc_names.txt').read().split()
        + ['QQQ', 'SPY', 'SMH', 'XLK', 'IWM', 'TLT', 'GLD'])
days = pd.bdate_range('2018-08-01', '2026-12-11')
def one(d):
    u = f"https://cdn.finra.org/equity/regsho/daily/CNMSshvol{d:%Y%m%d}.txt"
    for k in range(3):
        try:
            r = requests.get(u, timeout=60)
            if r.status_code == 404 or r.status_code == 403: return None
            if r.ok:
                x = pd.read_csv(io.StringIO(r.text), sep='|', usecols=['Date', 'Symbol', 'ShortVolume', 'TotalVolume'], dtype={'Symbol': str})
                x = x[x.Symbol.isin(U)]; return x
        except Exception: pass
    return None
with ThreadPoolExecutor(16) as ex: res = [x for x in ex.map(one, days) if x is not None]
d = pd.concat(res); d.to_csv('/tmp/claude-0/finra_shvol.csv.gz', index=False, compression='gzip')
print(len(res), 'days', len(d), 'rows', d.Date.min(), d.Date.max(), file=sys.stderr)
