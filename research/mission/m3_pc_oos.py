"""TRUE out-of-sample test of the equity put/call contrarian signal (17 Dec 2026, run H). m3_pc_skew.md (12 Dec) found 5-day
t ~3 in 2013-19 but 0 in 2007-12, and the free file stopped in Oct 2019. NEW data: Cboe daily market statistics JSON
(cdn.cboe.com/data/us/options/market_statistics/daily/<date>_daily_options) still has EQUITY PUT/CALL RATIO every day ->
2019-11..2026-12 never seen. SAME rule as before, fixed in advance: z = (5d mean - 252d mean) / 252d sd at the close;
corr with next 5d / 20d SPY & QQQ return (non-overlapping). Also MRD entries (live rule) next-day return when z > 1 vs rest.
Pass = 5d t >= 2 in 2020-26 with the same sign as 2013-19."""
import os, io, sys, json, numpy as np, pandas as pd, yfinance as yf, requests
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
import core_shadow as cs
HERE = os.path.dirname(os.path.abspath(__file__))
cache = os.path.join(HERE, 'cboe_equity_pc.csv')
old = requests.get('https://cdn.cboe.com/resources/options/volume_and_call_put_ratios/equitypc.csv', timeout=60).text
o = pd.read_csv(io.StringIO(old), skiprows=2); o.columns = [c.strip() for c in o.columns]
o['DATE'] = pd.to_datetime(o.DATE.astype(str).str.strip(), format='mixed'); o = o.set_index('DATE')['P/C Ratio'].astype(float)
have = pd.read_csv(cache, index_col=0, parse_dates=True).iloc[:, 0] if os.path.exists(cache) else pd.Series(dtype=float)
days = [d for d in pd.bdate_range('2019-10-01', '2026-12-16') if d not in have.index]
def one(d):
    try:
        r = requests.get(f'https://cdn.cboe.com/data/us/options/market_statistics/daily/{d:%Y-%m-%d}_daily_options', timeout=30)
        if r.status_code != 200: return d, None
        for x in r.json().get('ratios', []):
            if x['name'] == 'EQUITY PUT/CALL RATIO': return d, float(x['value'])
    except Exception: pass
    return d, None
with ThreadPoolExecutor(8) as ex: got = [x for x in ex.map(one, days) if x[1] is not None and x[1] > 0]
new = pd.concat([have, pd.Series(dict(got), dtype=float)]).sort_index()
new = new[~new.index.duplicated()]; new.to_frame('equity_pc').to_csv(cache)
pc = pd.concat([o[o.index < new.index.min()], new]).sort_index()
ov = o.index.intersection(new.index)
px = yf.download(['SPY', 'QQQ'] + cs.MRD[1:], start='2006-01-01', auto_adjust=True, progress=False)
C = px['Close']
s = pc.reindex(C.index).ffill(limit=3); z = (s.rolling(5).mean() - s.rolling(252, min_periods=200).mean()) / s.rolling(252, min_periods=200).std()
out = ['# Equity put/call contrarian: true out-of-sample 2020-26 (17 Dec 2026, run H)\n',
       f'Old file to {o.index.max():%Y-%m-%d}; new daily JSON {new.index.min():%Y-%m-%d}..{new.index.max():%Y-%m-%d} ({len(new)} days).'
       + (f' Overlap check: {len(ov)} days, max abs diff {abs(o.reindex(ov) - new.reindex(ov)).max():.3f}.' if len(ov) else '') + '\n',
       '| sym | h | period | n | corr | t | fwd z>1 % | fwd rest % |', '|---|---|---|---|---|---|---|---|']
res = {}
for sym in ['SPY', 'QQQ']:
    for h in (5, 20):
        f = C[sym].shift(-h) / C[sym] - 1
        for per, a, b in [('2007-12', '2007', '2012'), ('2013-19', '2013', '2019-10'), ('2020-26 OOS', '2020', '2026')]:
            x = pd.DataFrame({'z': z, 'f': f}).loc[a:b].dropna().iloc[::h]
            c = np.corrcoef(x.z, x.f)[0, 1]; t = c * np.sqrt((len(x) - 2) / (1 - c * c))
            res[(sym, h, per)] = t
            out.append(f'| {sym} | {h} | {per} | {len(x)} | {c:+.3f} | {t:+.2f} | {x[x.z>1].f.mean()*100:+.2f} | {x[x.z<=1].f.mean()*100:+.2f} |')
H, L = px['High'], px['Low']
w = cs.weights(C[cs.MRD].assign(TLT=C.QQQ, IAU=C.QQQ), H[cs.MRD].assign(TLT=H.QQQ, IAU=H.QQQ), L[cs.MRD].assign(TLT=L.QQQ, IAU=L.QQQ), start='2007-01-03')[cs.MRD]
R = C[cs.MRD].pct_change().shift(-1)
out += ['\nMRD entry days, next-day book return (bp), z > 1 vs rest:\n', '| period | n hi | hi bp | n rest | rest bp |', '|---|---|---|---|---|']
for per, a, b in [('2007-12', '2007', '2012'), ('2013-19', '2013', '2019-10'), ('2020-26 OOS', '2020', '2026')]:
    act = (w.sum(axis=1) > 0) & z.notna()
    r = (w[act] * R[act]).sum(axis=1).loc[a:b].dropna(); hz = (z.reindex(r.index) > 1)
    out.append(f'| {per} | {hz.sum()} | {r[hz].mean()*1e4:+.1f} | {(~hz).sum()} | {r[~hz].mean()*1e4:+.1f} |')
ok = [k for k in [('SPY', 5), ('QQQ', 5)] if res[(k[0], k[1], '2020-26 OOS')] >= 2]
out.append(f"\nVerdict: 5-day OOS t SPY {res[('SPY',5,'2020-26 OOS')]:+.2f}, QQQ {res[('QQQ',5,'2020-26 OOS')]:+.2f} -> {'PASS-candidate' if len(ok) == 2 else 'FAIL'}")
out.append(f'Today: equity P/C {pc.iloc[-1]:.2f}, z {z.dropna().iloc[-1]:+.2f}')
open(os.path.join(HERE, 'm3_pc_oos.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
