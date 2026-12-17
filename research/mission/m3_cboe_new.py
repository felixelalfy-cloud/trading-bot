"""New Cboe index data (17 Dec 2026, run H): VVIX (2006+), implied correlation COR3M/COR1M (2006+), dispersion DSPX (2014+),
VIX/VIX3M term structure (2009+). Two questions, both point-in-time (feature vs its own trailing 252d median):
 A) MRD trades (live rule, QQQ/SMH/XLK): next-day return when the feature is HIGH vs LOW at the entry close -> size tilt?
 B) QQQ timing: next 20d QQQ return when HIGH vs LOW (non-overlapping 20d blocks for the t-stat).
Pass rule: same sign and t >= 2 in both halves (2007-16 / 2017-26; DSPX 2015-20 / 2021-26)."""
import sys, os, io, numpy as np, pandas as pd, yfinance as yf, requests
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
import core_shadow as cs

def cboe(n):
    t = requests.get(f"https://cdn.cboe.com/api/global/us_indices/daily_prices/{n}_History.csv", timeout=30).text
    d = pd.read_csv(io.StringIO(t)); d.columns = [c.upper() for c in d.columns]
    col = 'CLOSE' if 'CLOSE' in d.columns else d.columns[-1]
    return pd.Series(pd.to_numeric(d[col], errors='coerce').values, index=pd.to_datetime(d['DATE'])).sort_index().dropna()

vix = cboe('VIX')
F = {'VVIX': cboe('VVIX'), 'COR3M': cboe('COR3M'), 'COR1M': cboe('COR1M'), 'DSPX': cboe('DSPX'),
     'VIX/VIX3M': (vix / cboe('VIX3M')).dropna(), 'VVIX/VIX': (cboe('VVIX') / vix).dropna()}
px = yf.download(cs.MRD, start='2005-01-01', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']
w = cs.weights(C.assign(TLT=C.QQQ, IAU=C.QQQ), H.assign(TLT=H.QQQ, IAU=H.QQQ), L.assign(TLT=L.QQQ, IAU=L.QQQ), start='2006-03-01')[cs.MRD]
R = C.pct_change().shift(-1)
q = C['QQQ']; fwd20 = q.shift(-20) / q - 1

def tdiff(a, b):
    return (a.mean() - b.mean()) / np.sqrt(a.var() / len(a) + b.var() / len(b))

out = ['# New Cboe indexes: MRD size tilt and QQQ timing (17 Dec 2026, run H)\n',
       'HIGH = feature above its trailing 252-day median at the close (point-in-time). A = MRD next-day return per entry after 0.06% round trip (bp). B = next 20d QQQ return, non-overlapping blocks (%).\n',
       '| feature | half | A n hi/lo | A hi bp | A lo bp | A t | B n hi/lo | B hi % | B lo % | B t |', '|---|---|---|---|---|---|---|---|---|---|']
verdict = []
for name, f in F.items():
    hi = (f > f.rolling(252, min_periods=200).median()).reindex(C.index).ffill()
    ok = hi.notna() & f.rolling(252, min_periods=200).median().reindex(C.index).ffill().notna()
    halves = [('2015', '2020'), ('2021', '2026')] if name == 'DSPX' else [('2007', '2016'), ('2017', '2026')]
    if name.startswith('VIX/'): halves = [('2010', '2017'), ('2018', '2026')]
    ts = []
    for lo, hi_y in halves:
        rows = []
        for s in cs.MRD:
            e = (w[s] > 0) & ok
            sel = e[e].index
            sel = sel[(sel >= lo) & (sel <= hi_y + '-12-31')]
            rows.append(pd.DataFrame({'r': R[s].reindex(sel) - 2 * cs.COST, 'h': hi.reindex(sel).astype(bool)}))
        D = pd.concat(rows).dropna()
        a, b = D[D.h].r, D[~D.h].r; tA = tdiff(a, b)
        idx = q.loc[lo:hi_y + '-12-31'].index[::20]
        B = pd.DataFrame({'r': fwd20.reindex(idx), 'h': hi.reindex(idx), 'ok': ok.reindex(idx)}).dropna()
        B = B[B.ok.astype(bool)]; ba, bb = B[B.h.astype(bool)].r, B[~B.h.astype(bool)].r; tB = tdiff(ba, bb)
        ts.append((tA, tB))
        out.append(f'| {name} | {lo}-{hi_y} | {len(a)}/{len(b)} | {a.mean()*1e4:+.1f} | {b.mean()*1e4:+.1f} | {tA:+.2f} | {len(ba)}/{len(bb)} | {ba.mean()*100:+.2f} | {bb.mean()*100:+.2f} | {tB:+.2f} |')
    for k, lab in [(0, 'MRD tilt'), (1, 'QQQ timing')]:
        t1, t2 = ts[0][k], ts[1][k]
        if np.sign(t1) == np.sign(t2) and min(abs(t1), abs(t2)) >= 2: verdict.append(f'{name} {lab}: PASS-candidate (t {t1:+.2f}/{t2:+.2f})')
        elif np.sign(t1) == np.sign(t2) and min(abs(t1), abs(t2)) >= 1.2: verdict.append(f'{name} {lab}: watch (t {t1:+.2f}/{t2:+.2f})')
out.append('\nVerdict lines (others = FAIL):\n' + ('\n'.join('- ' + v for v in verdict) if verdict else '- none: all FAIL'))
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'm3_cboe_new.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
