"""12 Dec 2026 (worker): truly unseen period for the pre-auction short: 1987-2005 with Vanguard Long-Term Treasury fund VUSTX
(TLT starts 2002). Fund pays dividends at month-end (adjusted data jumps there), so the last 3 + first 2 trading days of each
month are dropped from BOTH groups. Window fixed as live: return days -4..0 of each 30y auction (auction_dates_30y.csv, 1979+).
Treasury paused 30y issuance Nov 2001 - Feb 2006 -> few events 2002-05."""
import pandas as pd, numpy as np, yfinance as yf
A = pd.to_datetime(pd.read_csv('auction_dates_30y.csv').date)
c = yf.download('VUSTX', start='1986-01-01', end='2026-12-12', auto_adjust=True, progress=False)['Close'].squeeze()
r = c.pct_change().dropna(); idx = r.index
w = pd.Series(False, index=idx)
for a in A:
    i = idx.searchsorted(a)
    if i < len(idx) and idx[i] == a: w.iloc[max(0, i - 4):i + 1] = True
ym = idx.to_period('M'); rank = pd.Series(1, index=idx).groupby(ym).cumsum(); cnt = pd.Series(1, index=idx).groupby(ym).transform('sum')
clean = (rank > 2) & ((cnt - rank) >= 3)
rows = []
for per, a, b in [('1987-95', '1987', '1995'), ('1996-2005', '1996', '2005'), ('2006-15', '2006', '2015'), ('2016-26', '2016', '2026')]:
    rr = r.loc[a:b]; W = w.loc[a:b]; K = clean.loc[a:b]
    x, o = rr[W & K], rr[~W & K]
    t = (x.mean() - o.mean()) / np.sqrt(x.var() / len(x) + o.var() / len(o))
    sl = -(W & K).astype(float) * rr   # short only on clean window days (rough)
    rows.append(dict(period=per, auctions=int(((A >= a) & (A < str(int(b) + 1))).sum()), win_days=len(x), win_bp=round(x.mean() * 1e4, 1),
                     other_bp=round(o.mean() * 1e4, 1), diff_t=round(t, 2), short_bp_per_yr=round(sl.sum() / (len(rr) / 252) * 1e4)))
R = pd.DataFrame(rows); print(R.to_string())
open('m3_auction_1980s.md', 'w').write('# Pre-auction window in VUSTX incl. unseen 1987-2005 (12 Dec 2026)\n\nMonth-end/start days dropped (fund dividends).\n\n' + R.to_markdown(index=False) + '\n')
