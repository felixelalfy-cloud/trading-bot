"""tme instrument: TLT/VGLT (live, 0.5) vs TIP (TIPS ETF) vs half/half (13 Dec 2026, worker). TIP month-end window had
per-trade t 2.6 / 2.2 (watch_shadow) and alone Sharpe 0.86/0.83 (m3_tme_tip_mbb.md). Next to core (MRD 1/3 each + ROT 0.5),
no cap, cost 3 bp/side, last 3 trading days. Halves 2006-15 / 2016-26. Change only if +0.05 engine Sharpe in BOTH halves
at equal or lower gross."""
import numpy as np, pandas as pd, yfinance as yf
raw = yf.download(['QQQ', 'SMH', 'XLK', 'TLT', 'IAU', 'TIP'], start='2004-06-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L = raw['Close'], raw['High'], raw['Low']; R = C.pct_change().shift(-1); idx = C['QQQ'].dropna().index
W = pd.DataFrame(0.0, index=idx, columns=['QQQ', 'SMH', 'XLK', 'TLT', 'IAU'])
for s in ('QQQ', 'SMH', 'XLK'):
    c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]); d = c.diff()
    rsi = 100 - 100 / (1 + d.clip(lower=0).ewm(alpha=0.5).mean() / (-d.clip(upper=0)).ewm(alpha=0.5).mean())
    W[s] = (((ibs < 0.3) | ((rsi < 20) & (c > c.rolling(200).mean()))).reindex(idx).fillna(False)) / 3
mom = (C[['TLT', 'IAU']] / C[['TLT', 'IAU']].shift(126) - 1).reindex(idx); hold = None; days = list(idx)
for k, D in enumerate(days):
    if k + 1 == len(days) or days[k + 1].month != D.month:
        m = mom.loc[D].dropna()
        if len(m) == 2: b = m.idxmax(); hold = b if m[b] > 0 else None
    if hold: W.loc[D, hold] = 0.5
ym = pd.Series(idx.to_period('M'), index=idx); pos = ym.groupby(ym).cumcount(ascending=False)
win = ((pos >= 1) & (pos <= 3)).astype(float)       # held after closes of days -4..-2 -> returns of the last 3 days
def perf(extra):
    X = pd.concat([W, extra], axis=1); X = X.T.groupby(level=0).sum().T
    c = X.diff().abs().fillna(X.abs()).sum(axis=1) * 0.0003; x = (X * R[X.columns]).sum(axis=1) - c
    return {per: round(x.loc[a:b].mean() / x.loc[a:b].std() * np.sqrt(252), 3) for per, a, b in [('06-15', '2006', '2015'), ('16-26', '2016', '2026')]}
rows = []
for nm, ex in [('no tme', pd.DataFrame(index=idx)), ('TLT 0.5 (live, VGLT proxy)', pd.DataFrame({'TLT': win * 0.5})),
               ('TIP 0.5', pd.DataFrame({'TIP': win * 0.5})), ('TIP 1.0', pd.DataFrame({'TIP': win * 1.0})),
               ('TLT 0.25 + TIP 0.25', pd.DataFrame({'TLT': win * 0.25, 'TIP': win * 0.25})), ('TLT 0.5 + TIP 0.5', pd.DataFrame({'TLT': win * 0.5, 'TIP': win * 0.5}))]:
    r = perf(ex); rows.append(dict(variant=nm, sharpe_06_15=r['06-15'], sharpe_16_26=r['16-26']))
o = pd.DataFrame(rows).to_markdown(index=False); print(o)
open('m4_tme_tip_swap.md', 'w').write('# tme instrument: TLT vs TIP (13 Dec 2026)\n\n' + __doc__ + '\n\n' + o + '\n')
