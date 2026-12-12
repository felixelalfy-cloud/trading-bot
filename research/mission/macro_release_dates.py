"""Release dates of US jobs report (PAYEMS) and CPI (CPIAUCSL) from ALFRED vintages (12 Dec 2026, worker).
alfredgraph.csv returns at most 12 vintage columns per call (named <SERIES>_<YYYYMMDD> = the requested date), so per month we
ask 12-13 calendar days and take the first date on which last month's observation exists. Output: macro_release_dates.csv."""
import io, sys, time, requests, pandas as pd
from concurrent.futures import ThreadPoolExecutor
def vint(series, dates):
    url = (f"https://alfred.stlouisfed.org/graph/alfredgraph.csv?id={','.join([series]*len(dates))}"
           f"&vintage_date={','.join(d.strftime('%Y-%m-%d') for d in dates)}")
    for k in range(4):
        try:
            r = requests.get(url, timeout=90)
            if r.ok and r.text.startswith('observation_date'):
                d = pd.read_csv(io.StringIO(r.text), index_col=0, parse_dates=True)
                return {pd.Timestamp(c.split('_')[-1]): d[c].last_valid_index() for c in d.columns}
        except Exception: pass
        time.sleep(3)
    return {}
WIN = {'PAYEMS': [list(range(0, 12))], 'CPIAUCSL': [list(range(9, 21)), list(range(20, 27))]}
def one(args):
    series, m = args; obs = m - pd.DateOffset(months=1); got = {}
    for days in WIN[series]:
        ds = [m + pd.Timedelta(days=x - 1) for x in days]
        got.update(vint(series, ds))
        hit = [d for d in sorted(got) if got[d] is not None and got[d] >= obs]
        if hit: break
    first = sorted(got)[0] if got else None
    if not hit or first is None or (got[first] is not None and got[first] >= obs): return None   # baseline already had it -> unknown
    return dict(series=series, release_date=hit[0].date(), obs_month=obs.date())
months = pd.date_range('2000-02-01', '2026-12-01', freq='MS')
jobs = [(s, m) for s in ['PAYEMS', 'CPIAUCSL'] for m in months]
with ThreadPoolExecutor(16) as ex: res = list(ex.map(one, jobs))
df = pd.DataFrame([r for r in res if r]).sort_values(['series', 'release_date'])
df.to_csv('macro_release_dates.csv', index=False)
print(df.groupby('series').size(), file=sys.stderr)
print(df.assign(day=pd.to_datetime(df.release_date).dt.day).groupby('series').day.describe(), file=sys.stderr)
