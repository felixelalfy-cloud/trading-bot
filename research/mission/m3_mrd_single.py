"""Which ETF drives the weak single-signal MRD days since 2016? (13 Dec 2026, worker; follow-up of m3_mrd_breadth.md)
Next-day return of a signalling ETF when it is the ONLY one of QQQ/SMH/XLK that signals, per ETF and period."""
import numpy as np, pandas as pd, yfinance as yf
S = ['QQQ', 'SMH', 'XLK']
raw = yf.download(S, start='1999-01-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L = raw['Close'], raw['High'], raw['Low']; nxt = C.pct_change().shift(-1)
sig = pd.DataFrame(index=C.index)
for s in S:
    c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]); d = c.diff()
    rsi = 100 - 100 / (1 + d.clip(lower=0).ewm(alpha=0.5).mean() / (-d.clip(upper=0)).ewm(alpha=0.5).mean())
    sig[s] = ((ibs < 0.3) | ((rsi < 20) & (c > c.rolling(200).mean())))
n = sig.sum(axis=1); rows = []
for per, a, b in [('2001-05', '2001', '2005'), ('2006-15', '2006', '2015'), ('2016-26', '2016', '2026')]:
    for s in S:
        m = (sig[s] & (n == 1)).loc[a:b]; r = nxt[s].loc[a:b][m].dropna()
        m3 = (sig[s] & (n >= 2)).loc[a:b]; r3 = nxt[s].loc[a:b][m3].dropna()
        rows.append(dict(period=per, etf=s, alone_n=len(r), alone_bp=round(r.mean() * 1e4, 1), alone_t=round(r.mean() / r.std() * np.sqrt(len(r)), 2),
                         with_others_n=len(r3), with_others_bp=round(r3.mean() * 1e4, 1)))
o = pd.DataFrame(rows).to_markdown(index=False); print(o)
open('m3_mrd_single.md', 'w').write('# MRD single-ETF signals by ETF (13 Dec 2026)\n\n' + __doc__ + '\n\n' + o + '\n')
