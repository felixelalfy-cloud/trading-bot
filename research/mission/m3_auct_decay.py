"""Is the 30y pre-auction short (auct, live on paper from 6 Jan) fading? (17 Dec 2026, run H). Same check as m3_tme_decay.md.
TLT daily returns; window = days -4..0 relative to each 30y auction day (short entered at the close of day -5, covered at the
auction-day close). Short P&L per window = -(TLT return over the window). Per year and rolling 24-window mean."""
import os, numpy as np, pandas as pd, yfinance as yf
HERE = os.path.dirname(os.path.abspath(__file__))
c = yf.download('TLT', start='2002-08-01', auto_adjust=True, progress=False)['Close'].squeeze()
r = c.pct_change().dropna()
au = pd.to_datetime(pd.read_csv(os.path.join(HERE, 'auction_dates_30y.csv'))['date'])
au = au[(au > r.index[10]) & (au <= r.index[-1])]
rows = []
for a in au:
    i = r.index.searchsorted(a)
    if i >= len(r) or r.index[i] != a: continue
    seg = r.iloc[i - 4:i + 1]
    rows.append(dict(d=a, short=-((1 + seg).prod() - 1)))
W = pd.DataFrame(rows).set_index('d').short
t = lambda x: x.mean() / x.std() * np.sqrt(len(x)) if len(x) > 2 else np.nan
out = ['# auct fading check on TLT (17 Dec 2026, run H)\n', 'Short TLT days -4..0 of each 30y auction (incl. reopenings + 30y TIPS). Window P&L of the short, before costs.\n',
       '| year | windows | mean bp | up % |', '|---|---|---|---|']
for y, g in W.groupby(W.index.year):
    out.append(f'| {y} | {len(g)} | {g.mean()*1e4:+.0f} | {(g>0).mean()*100:.0f} |')
for lo, hi in [(2003, 2009), (2010, 2016), (2017, 2022), (2023, 2026), (2025, 2026)]:
    s = W[(W.index.year >= lo) & (W.index.year <= hi)]
    out.append(f'- {lo}-{hi}: {len(s)} windows, mean {s.mean()*1e4:+.0f} bp, t {t(s):+.2f}, up {(s>0).mean()*100:.0f}%')
out.append('\nLast 12 windows: ' + ', '.join(f'{d:%Y-%m-%d} {v*1e4:+.0f}' for d, v in W.iloc[-12:].items()))
open(os.path.join(HERE, 'm3_auct_decay.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
