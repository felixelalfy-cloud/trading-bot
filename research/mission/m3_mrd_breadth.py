"""MRD: does the next-day bounce depend on how many of QQQ/SMH/XLK signal the same day? (13 Dec 2026, worker)
If single-symbol signals are as good per unit as 3-symbol signals, a 'concentrate the free slots' sizing (weight 1/n_signals,
max 1.0 total) would use idle capital. Halves 2006-15 (MRD unseen) / 2016-26. Cost 3 bp/side.
Pass for a sizing change: variant Sharpe +0.05 in both halves vs live (1/3 per symbol)."""
import numpy as np, pandas as pd, yfinance as yf
S = ['QQQ', 'SMH', 'XLK']
raw = yf.download(S, start='2004-06-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L = raw['Close'], raw['High'], raw['Low']
sig = pd.DataFrame(index=C.index)
for s in S:
    c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]); d = c.diff()
    rsi = 100 - 100 / (1 + d.clip(lower=0).ewm(alpha=0.5).mean() / (-d.clip(upper=0)).ewm(alpha=0.5).mean())
    sig[s] = ((ibs < 0.3) | ((rsi < 20) & (c > c.rolling(200).mean()))).astype(float)
nxt = C.pct_change().shift(-1)
n = sig.sum(axis=1)
rows = []
for per, a, b in [('2006-15', '2006', '2015'), ('2016-26', '2016', '2026')]:
    for k in (1, 2, 3):
        m = (n.loc[a:b] == k)
        X = nxt.loc[a:b]; Sg = sig.loc[a:b]
        r = pd.Series(np.concatenate([X[s][(Sg[s] == 1) & m].dropna().values for s in S]))
        rows.append(dict(period=per, n_signals=k, days=int(m.sum()), mean_bp=round(r.mean() * 1e4, 1), t=round(r.mean() / r.std() * np.sqrt(len(r)), 2)))
o1 = pd.DataFrame(rows).to_markdown(index=False)
def port(W):
    c = W.diff().abs().fillna(W.abs()).sum(axis=1) * 0.0003; x = (W * nxt).sum(axis=1) - c
    return x
live = sig / 3
conc = sig.div(n.replace(0, np.nan), axis=0).fillna(0)          # all capital into whatever signals
half = sig.div(n.replace(0, np.nan).clip(lower=2), axis=0).fillna(0)  # max 0.5 per symbol
rows = []
for nm, W in [('live 1/3 each', live), ('1/n (max 1.0 per symbol)', conc), ('max 0.5 per symbol', half)]:
    x = port(W)
    for per, a, b in [('2006-15', '2006', '2015'), ('2016-26', '2016', '2026')]:
        y = x.loc[a:b]; e = (1 + y).cumprod()
        rows.append(dict(variant=nm, period=per, cagr=round((e.iloc[-1] ** (252 / len(y)) - 1) * 100, 1), sharpe=round(y.mean() / y.std() * np.sqrt(252), 2),
                         maxdd=round((e / e.cummax() - 1).min() * 100, 1), avg_gross=round(W.loc[a:b].sum(axis=1).mean(), 2)))
o2 = pd.DataFrame(rows).to_markdown(index=False); print(o1); print(o2)
open('m3_mrd_breadth.md', 'w').write('# MRD signal breadth and slot sizing (13 Dec 2026)\n\n' + __doc__ + '\n\nNext-day return per signalling symbol:\n\n' + o1 + '\n\nSizing variants (MRD alone):\n\n' + o2 + '\n')
