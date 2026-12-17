"""17 Dec 2026 (worker, run N): upcoming-season timing check for the PEAD engine. Engine uses Yahoo earnings timestamps to pick the
reaction day (pre-noon -> same day, else next day). Cross-check against the Nasdaq earnings calendar (date + time-pre-market /
time-after-hours) for the next ~7 weeks. Mismatches in DATE or SESSION would make the engine look at the wrong day."""
import os, sys, json, urllib.request, warnings, pandas as pd, yfinance as yf
from concurrent.futures import ThreadPoolExecutor
warnings.filterwarnings('ignore')
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(H))
cfg = json.load(open(os.path.join(ROOT, 'research/brute/live_tomorrow.json')))
syms = sorted({s for st in cfg['strategies'] if st['kind'] == 'pead' for s in st['symbols']})
days = [d.strftime('%Y-%m-%d') for d in pd.bdate_range('2026-12-17', '2027-02-05')]
def nq(d):
    try:
        j = json.load(urllib.request.urlopen(urllib.request.Request(f'https://api.nasdaq.com/api/calendar/earnings?date={d}', headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/json'}), timeout=45))
        return [(r['symbol'], d, r.get('time')) for r in (j.get('data') or {}).get('rows') or [] if r['symbol'] in syms]
    except Exception: return []
with ThreadPoolExecutor(20) as ex: N = pd.DataFrame([x for rs in ex.map(nq, days) for x in rs], columns=['sym', 'n_date', 'n_time'])
def yq(s):
    try:
        e = yf.Ticker(s).get_earnings_dates(limit=4)
        out = []
        for ts in (e.index if e is not None else []):
            ts = pd.Timestamp(ts); ts = ts.tz_convert('America/New_York') if ts.tzinfo else ts.tz_localize('America/New_York')
            if pd.Timestamp('2026-12-17', tz='America/New_York') <= ts <= pd.Timestamp('2027-02-06', tz='America/New_York'): out.append((s, ts))
        return out
    except Exception: return []
with ThreadPoolExecutor(6) as ex: Y = pd.DataFrame([x for rs in ex.map(yq, syms) for x in rs], columns=['sym', 'y_ts'])
M = N.merge(Y, on='sym', how='outer')
M['y_date'] = M.y_ts.dt.strftime('%Y-%m-%d'); M['y_sess'] = M.y_ts.map(lambda t: '' if pd.isna(t) else ('pre' if t.hour < 12 else 'post'))
M['n_sess'] = M.n_time.map({'time-pre-market': 'pre', 'time-after-hours': 'post'}).fillna('?')
M['date_ok'] = M.y_date == M.n_date
M['sess_ok'] = (M.y_sess == M.n_sess) | (M.n_sess == '?')
both = M.dropna(subset=['n_date', 'y_date'])
res = dict(nasdaq_events=len(N), yahoo_events=len(Y), matched_sym=len(both), same_date=int(both.date_ok.sum()), same_session=int((both.date_ok & both.sess_ok).sum()),
           nasdaq_session_unknown=int((both.n_sess == '?').sum()), only_nasdaq=int(M.y_date.isna().sum()), only_yahoo=int(M.n_date.isna().sum()))
print(res)
bad = both[~(both.date_ok & both.sess_ok)][['sym', 'n_date', 'n_sess', 'y_ts']]
print(bad.to_string())
open(os.path.join(H, 'pead_timing_check.md'), 'w').write('# PEAD release timing: Yahoo vs Nasdaq for 17 Dec 2026 - 5 Feb 2027 (run N)\n\n' + __doc__ + '\n\n' + pd.DataFrame([res]).to_markdown(index=False)
    + '\n\n## Mismatches\n\n' + (bad.to_markdown(index=False) if len(bad) else 'none') + '\n')
