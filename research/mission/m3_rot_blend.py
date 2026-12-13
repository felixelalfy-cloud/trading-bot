"""ROT lookback blend (13 Dec 2026, worker): live ROT = best of TLT/IAU by 126-day return if > 0 (50%). Blend = average of the
63/126/252-day returns (less dependence on one lookback). Monthly at the last trading day's close, cost 3 bp/side.
Measured alone and next to MRD (1/3 each QQQ/SMH/XLK). Halves 2006-15 / 2016-26. Change only if +0.05 Sharpe in both."""
import numpy as np, pandas as pd, yfinance as yf
raw = yf.download(['QQQ', 'SMH', 'XLK', 'TLT', 'IAU'], start='2004-06-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L = raw['Close'], raw['High'], raw['Low']; R = C.pct_change().shift(-1)
idx = C['QQQ'].dropna().index
mrd = pd.DataFrame(index=idx)
for s in ('QQQ', 'SMH', 'XLK'):
    c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]); d = c.diff()
    rsi = 100 - 100 / (1 + d.clip(lower=0).ewm(alpha=0.5).mean() / (-d.clip(upper=0)).ewm(alpha=0.5).mean())
    mrd[s] = (((ibs < 0.3) | ((rsi < 20) & (c > c.rolling(200).mean()))).astype(float) / 3).reindex(idx)
def rot(lbs):
    m = sum(C[['TLT', 'IAU']] / C[['TLT', 'IAU']].shift(l) - 1 for l in lbs) / len(lbs)
    W = pd.DataFrame(0.0, index=idx, columns=['TLT', 'IAU']); hold = None
    days = list(idx)
    for k, D in enumerate(days):
        if k + 1 == len(days) or days[k + 1].month != D.month:
            x = m.loc[D].dropna()
            if len(x) == 2: b = x.idxmax(); hold = b if x[b] > 0 else None
        if hold: W.loc[D, hold] = 0.5
    return W
def perf(W, a, b):
    c = W.diff().abs().fillna(W.abs()).sum(axis=1) * 0.0003; x = ((W * R[W.columns]).sum(axis=1) - c).loc[a:b]
    return round(x.mean() / x.std() * np.sqrt(252), 2), round(x.mean() * 252 * 100, 1)
rows = []
for nm, lbs in [('live 126', (126,)), ('blend 63/126/252', (63, 126, 252)), ('63', (63,)), ('252', (252,))]:
    W = rot(lbs); r = dict(variant=nm)
    for per, a, b in [('06-15', '2006', '2015'), ('16-26', '2016', '2026')]:
        r[f'rot_sharpe_{per}'], r[f'rot_pct_{per}'] = perf(W, a, b)
        r[f'core_sharpe_{per}'], r[f'core_pct_{per}'] = perf(pd.concat([mrd, W], axis=1), a, b)
    rows.append(r)
o = pd.DataFrame(rows).to_markdown(index=False); print(o)
open('m3_rot_blend.md', 'w').write('# ROT lookback blend (13 Dec 2026)\n\n' + __doc__ + '\n\n' + o + '\n')
