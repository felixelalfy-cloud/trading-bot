"""Is the Treasury month-end effect (tme, live on paper from 28 Dec) fading? (17 Dec 2026, run H)
TLT (2003+) daily total returns; window = last 3 trading days of each month (entry at the close 4 days before month end).
Per year: window mean bp/day, other-days mean, window-minus-other; rolling 36-month window sum; 2025-26 month by month.
Also: does the window move EARLIER (front-running: days -6..-4 getting stronger, last day weaker)?"""
import os, numpy as np, pandas as pd, yfinance as yf
HERE = os.path.dirname(os.path.abspath(__file__))
c = yf.download('TLT', start='2002-08-01', auto_adjust=True, progress=False)['Close'].squeeze()
r = c.pct_change().dropna()
ym = r.index.to_period('M')
pos = r.groupby(ym).cumcount(ascending=False)          # 0 = last trading day of month
r = r[ym < pd.Period('2026-12', 'M')]; pos = pos.loc[r.index]; ym = r.index.to_period('M')
win = pos <= 2
out = ['# tme fading check on TLT (17 Dec 2026, run H)\n', 'Window = last 3 trading days (pos 0..2, 0 = month end). bp per day.\n',
       '| year | window bp | other bp | diff | window days up % |', '|---|---|---|---|---|']
for y, g in r.groupby(r.index.year):
    w_ = g[win.loc[g.index]]; o = g[~win.loc[g.index]]
    out.append(f'| {y} | {w_.mean()*1e4:+.1f} | {o.mean()*1e4:+.1f} | {(w_.mean()-o.mean())*1e4:+.1f} | {(w_>0).mean()*100:.0f} |')
out += ['\nBy position (0 = last day), bp/day, three eras:\n', '| era | -6 | -5 | -4 | -3 | -2 | -1 | 0 | +1 (first day next month) |', '|---|---|---|---|---|---|---|---|---|']
first = r.groupby(ym).cumcount() == 0
for lo, hi in [(2003, 2010), (2011, 2018), (2019, 2026)]:
    m = (r.index.year >= lo) & (r.index.year <= hi)
    cells = [f'{r[m & (pos == k).values].mean()*1e4:+.1f}' for k in [6, 5, 4, 3, 2, 1, 0]]
    cells.append(f'{r[m & first.values].mean()*1e4:+.1f}')
    out.append(f'| {lo}-{hi} | ' + ' | '.join(cells) + ' |')
ms = r[win].groupby(ym[win]).apply(lambda x: (1 + x).prod() - 1)
roll = ms.rolling(36).mean() * 1e4
out.append('\nRolling 36-month average window return (bp per month-end window): ' + ', '.join(f'{p}: {roll[p]:+.0f}' for p in roll.index if p.month == 12 and pd.notna(roll[p])))
out.append('\n2025-26 month by month (window return %, TLT): ' + ', '.join(f'{p}: {v*100:+.2f}' for p, v in ms.items() if p.year >= 2025))
t = lambda x: x.mean() / x.std() * np.sqrt(len(x))
for lo, hi in [(2003, 2014), (2015, 2026), (2022, 2026)]:
    s = ms[(ms.index.year >= lo) & (ms.index.year <= hi)]
    out.append(f'- {lo}-{hi}: {len(s)} windows, mean {s.mean()*1e4:+.0f} bp, t {t(s):+.2f}, up {(s>0).mean()*100:.0f}%')
open(os.path.join(HERE, 'm3_tme_decay.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
