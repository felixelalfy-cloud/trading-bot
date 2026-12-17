"""Has the Treasury month-end gain moved EARLIER (front-running)? Check on OTHER bond ETFs than TLT (17 Dec 2026, run H).
m3_tme_decay.md (TLT) showed 2019-26 gains on days -6..-4 and a weaker last day. If it is real front-running it should show
in IEF/AGG/BND/TIP/VGLT/GOVT too. Compare mean bp/day of the early block (pos 3..5) and the live block (pos 0..2) by era.
No refit of the live window unless the shift shows on most ETFs in 2019-26 AND the early block beats the live block there."""
import os, numpy as np, pandas as pd, yfinance as yf
HERE = os.path.dirname(os.path.abspath(__file__))
syms = ['TLT', 'IEF', 'AGG', 'BND', 'TIP', 'VGLT', 'GOVT', 'SHY']
px = yf.download(syms, start='2003-01-01', auto_adjust=True, progress=False)['Close']
out = ['# tme: did the month-end gain move earlier? (17 Dec 2026, run H)\n', 'bp/day. live = last 3 trading days (pos 0..2); early = pos 3..5; t of (early) and (live) vs 0.\n',
       '| ETF | era | early bp | early t | live bp | live t | last day bp |', '|---|---|---|---|---|---|---|']
cnt = 0
for s in syms:
    r = px[s].pct_change().dropna(); r = r[r.index < '2026-12-01']
    ym = r.index.to_period('M'); pos = r.groupby(ym).cumcount(ascending=False)
    for lo, hi in [(2003, 2010), (2011, 2018), (2019, 2026)]:
        m = (r.index.year >= lo) & (r.index.year <= hi)
        if m.sum() < 500: continue
        e = r[m & pos.between(3, 5).values]; l = r[m & pos.between(0, 2).values]; z = r[m & (pos == 0).values]
        tt = lambda x: x.mean() / x.std() * np.sqrt(len(x))
        out.append(f'| {s} | {lo}-{hi} | {e.mean()*1e4:+.1f} | {tt(e):+.2f} | {l.mean()*1e4:+.1f} | {tt(l):+.2f} | {z.mean()*1e4:+.1f} |')
        if lo == 2019 and e.mean() > l.mean(): cnt += 1
out.append(f'\n2019-26: early block beats live block on {cnt} of {len(syms)} ETFs.')
open(os.path.join(HERE, 'm3_tme_shift.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
