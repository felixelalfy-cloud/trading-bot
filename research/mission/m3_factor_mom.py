"""L1: factor momentum (Ehsani-Linnainmaa style) on Ken French monthly factors.
Each month hold factors whose trailing 12m (or 1m) return > 0 (time-series) or top half (cross-section), equal weight.
Data: Ken French library (download zips to KF dir). Halves 1964-1994 / 1995-2026. Costs: 0 (paper factors) -> upper bound.
"""
import pandas as pd, numpy as np, io, sys, os
KF = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/kf'
def rd(fn):
    lines = open(os.path.join(KF, fn)).read().splitlines()
    st = next(i for i, l in enumerate(lines) if l.startswith(','))
    rows = []
    for l in lines[st+1:]:
        p = l.split(',')
        if len(p[0].strip()) != 6: break
        rows.append(p)
    df = pd.DataFrame(rows, columns=['d'] + [c.strip() for c in lines[st].split(',')[1:]])
    df.index = pd.PeriodIndex(df.pop('d').str.strip(), freq='M')
    return df.astype(float) / 100
f5 = rd('F-F_Research_Data_5_Factors_2x3.csv'); mom = rd('F-F_Momentum_Factor.csv')
F = f5[['SMB', 'HML', 'RMW', 'CMA']].join(mom.rename(columns=lambda c: 'UMD'), how='inner')
def stats(r):
    r = r.dropna(); m, s = r.mean(), r.std()
    return f"mean {m*1200:5.2f}%/yr  Sharpe {m/s*np.sqrt(12):5.2f}  t {m/s*np.sqrt(len(r)):5.2f}  n {len(r)}"
out = ['# L1 factor momentum (Ken French factors, gross, long-short paper factors)', '']
for lb in (1, 12):
    tr = F.rolling(lb).sum().shift(1)
    ts = (F * (tr > 0)).sum(1) / (tr > 0).sum(1).replace(0, np.nan)   # time-series FM
    ew = F.mean(1)
    ts_ex = ts - ew
    rk = tr.rank(1); cs = (F * (rk > 2.5)).sum(1) / (rk > 2.5).sum(1) - (F * (rk <= 2.5)).sum(1) / (rk <= 2.5).sum(1)
    for nm, r in [('TSFM', ts), ('equal-weight all 5', ew), ('TSFM - EW', ts_ex), ('CSFM top-bottom', cs)]:
        for a, b in [('1964', '1994'), ('1995', '2026')]:
            out.append(f"lb {lb:2d}m {nm:20s} {a}-{b}: " + stats(r[a:b]))
    out.append('')
open(os.path.join(os.path.dirname(__file__), 'm3_factor_mom.md'), 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
