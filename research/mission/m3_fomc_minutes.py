"""FOMC MINUTES release day (17 Dec 2026, run H; not tested before). Minutes come out 3 weeks after each decision (Wed 14:00 ET,
since Dec 2004). Day return of TLT/GLD/QQQ/SPY/UUP on the minutes day (= decision + 21 calendar days, next trading day if closed)
vs all other days. Halves 2005-15 / 2016-26. Pass = same sign, |t| >= 2 both halves, and > 6 bp (round-trip cost)."""
import os, numpy as np, pandas as pd, yfinance as yf
HERE = os.path.dirname(os.path.abspath(__file__))
F = pd.to_datetime(pd.read_csv(os.path.join(HERE, 'fomc_dates.csv')).date)
syms = ['TLT', 'GLD', 'QQQ', 'SPY', 'UUP']
C = yf.download(syms, start='2005-01-01', auto_adjust=True, progress=False)['Close']
R = C.pct_change()
idx = R.index
mdays = []
for f in F:
    m = f + pd.Timedelta(days=21); i = idx.searchsorted(m)
    if i < len(idx) and (idx[i] - m).days <= 3: mdays.append(idx[i])
mdays = pd.DatetimeIndex(sorted(set(mdays)))
out = ['# FOMC minutes day (17 Dec 2026, run H)\n', f'{len(mdays)} minutes days 2005-26. Day return bp (close to close) on the minutes day vs other days.\n',
       '| ETF | half | n | minutes bp | other bp | t | up % |', '|---|---|---|---|---|---|---|']
ver = []
for s in syms:
    ts = []
    for lo, hi in [('2005', '2015'), ('2016', '2026')]:
        r = R[s].loc[lo:hi].dropna(); m = r.index.isin(mdays)
        a, b = r[m], r[~m]; t = (a.mean() - b.mean()) / np.sqrt(a.var() / len(a) + b.var() / len(b)); ts.append((t, a.mean()))
        out.append(f'| {s} | {lo}-{hi} | {len(a)} | {a.mean()*1e4:+.1f} | {b.mean()*1e4:+.1f} | {t:+.2f} | {(a>0).mean()*100:.0f} |')
    (t1, m1), (t2, m2) = ts
    v = 'PASS-candidate' if np.sign(t1) == np.sign(t2) and min(abs(t1), abs(t2)) >= 2 and min(abs(m1), abs(m2)) > 0.0006 else ('watch' if np.sign(t1) == np.sign(t2) and min(abs(t1), abs(t2)) >= 1.2 else 'FAIL')
    ver.append(f'- {s}: {v} (t {t1:+.2f}/{t2:+.2f})')
out.append('\nVerdict:\n' + '\n'.join(ver))
open(os.path.join(HERE, 'm3_fomc_minutes.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
