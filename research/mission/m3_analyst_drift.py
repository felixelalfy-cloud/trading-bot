"""13 Dec 2026 (worker run E): analyst upgrade / downgrade drift on the 346 PEAD names (NEW data: yfinance upgrades_downgrades,
timestamped 2012-26). Rule fixed before looking: event = Action 'up' or 'down' (rating change, not target change).
Entry = close of the first session whose close comes after the event (event NY time < 15:30 on a trading day -> that day).
Hold h = 5/20/40 trading days, excess vs SPY, minus 0.10% round trip. Same-stock baseline = all days' h-day excess.
Periods 2012-18 / 2019-26; universes live 107 vs other 239 (unseen). Clustered t by event month.
Pass rule: excess - baseline t >= 2 (month-clustered) in BOTH periods and both universes, sign consistent."""
import json, os, sys, time, numpy as np, pandas as pd, yfinance as yf
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
cfg = json.load(open(os.path.join(HERE, '..', 'brute', 'live_tomorrow.json')))
live = [s for st in cfg['strategies'] if st['id'] == 'pead' for s in st['symbols']]
allp = [s for st in cfg['strategies'] if st['kind'] == 'pead' for s in st['symbols']]
cache = os.path.join(HERE, 'analyst_events.csv.gz')
if os.path.exists(cache):
    ev = pd.read_csv(cache, parse_dates=['ts'])
else:
    def one(s):
        for k in range(3):
            try:
                u = yf.Ticker(s).upgrades_downgrades
                if u is not None and len(u):
                    u = u.reset_index(); u['sym'] = s; return u
            except Exception: pass
            time.sleep(1 + k)
        return None
    with ThreadPoolExecutor(6) as ex: res = [r for r in ex.map(one, allp) if r is not None]
    ev = pd.concat(res, ignore_index=True).rename(columns={'GradeDate': 'ts'})
    ev = ev[ev.Action.isin(['up', 'down', 'init', 'main', 'reit'])]
    ev[['sym', 'ts', 'Firm', 'FromGrade', 'ToGrade', 'Action']].to_csv(cache, index=False)
    print('names with data', ev.sym.nunique())
ev['ts'] = pd.to_datetime(ev.ts)
ts = ev.ts.dt.tz_localize('UTC') if ev.ts.dt.tz is None else ev.ts
ev['ny'] = ts.dt.tz_convert('America/New_York')
px = yf.download(sorted(set(allp) | {'SPY'}), start='2012-01-01', end='2026-12-12', auto_adjust=True, progress=False, threads=True)['Close']
days = px.index
spy = px['SPY']
def entry_idx(t):
    d = pd.Timestamp(t.date())
    i = days.searchsorted(d)
    if i < len(days) and days[i] == d and (t.hour * 60 + t.minute) < 15 * 60 + 30: return i
    return i if (i < len(days) and days[i] > d) else i + 1
rows = []
for r in ev[ev.Action.isin(['up', 'down'])].itertuples():
    if r.sym not in px: continue
    i = entry_idx(r.ny)
    if i < 1 or i + 40 >= len(days): continue
    c = px[r.sym]
    if np.isnan(c.iloc[i]) or np.isnan(c.iloc[i - 1]): continue
    d0 = (c.iloc[i] / c.iloc[i - 1] - spy.iloc[i] / spy.iloc[i - 1]) * 100
    row = dict(sym=r.sym, day=days[i], act=r.Action, d0=d0, live=r.sym in live)
    for h in (5, 20, 40):
        row[f'x{h}'] = ((c.iloc[i + h] / c.iloc[i]) - (spy.iloc[i + h] / spy.iloc[i])) * 100 - 0.10
    rows.append(row)
E = pd.DataFrame(rows).drop_duplicates(['sym', 'day', 'act'])     # several brokers same day = one event
E['per'] = np.where(E.day < '2019-01-01', '2012-18', '2019-26')
# same-stock baseline: mean h-day excess over all days per sym and period
base = {}
for s in E.sym.unique():
    c = px[s]
    for h in (5, 20, 40):
        x = (c.shift(-h) / c - spy.shift(-h) / spy) * 100
        for p, (a, b) in {'2012-18': ('2012', '2018'), '2019-26': ('2019', '2026')}.items():
            base[(s, h, p)] = x[a:b].mean()
for h in (5, 20, 40): E[f'b{h}'] = [base[(s, h, p)] for s, p in zip(E.sym, E.per)]
def ct(x, g):
    m = x.groupby(g).sum(); n = x.groupby(g).size()
    # cluster-robust t of the mean: sum residuals by cluster
    res = (x - x.mean()).groupby(g).sum()
    se = np.sqrt((res ** 2).sum()) / len(x)
    return x.mean() / se if se > 0 else np.nan
out = ['# Analyst upgrade/downgrade drift (346 PEAD names, yfinance upgrades_downgrades)\n',
       f'Events (rating changes, one per sym/day/direction): {len(E)}; names {E.sym.nunique()}; from {E.day.min().date()}\n',
       'Edge = h-day excess vs SPY after 0.10% minus same-stock all-day baseline; t_cl = month-clustered t.\n',
       '| act | universe | period | n | day0 move % | h | excess % | edge % | t | t_cl |', '|---|---|---|---|---|---|---|---|---|---|']
for act in ('up', 'down'):
    for uni, m in (('live107', True), ('other239', False)):
        for p in ('2012-18', '2019-26'):
            g = E[(E.act == act) & (E.live == m) & (E.per == p)]
            if len(g) < 20: continue
            for h in (5, 20, 40):
                e = g[f'x{h}'] - g[f'b{h}']
                t = e.mean() / (e.std() / np.sqrt(len(e)))
                out.append(f'| {act} | {uni} | {p} | {len(g)} | {g.d0.mean():+.2f} | {h} | {g[f"x{h}"].mean():+.2f} | {e.mean():+.2f} | {t:.2f} | {ct(e, g.day.dt.to_period("M")):.2f} |')
txt = '\n'.join(out); print(txt)
open(os.path.join(HERE, 'm3_analyst_drift.md'), 'w').write(txt + '\n')
# trades not saved (re-created in ~1 min)
