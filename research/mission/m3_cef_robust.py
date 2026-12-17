"""17 Dec 2026 (worker, run N): robustness of the CEF discount weekly sleeve (m3_cef_discount.py, W passed both periods).
Checks: cost 0.10/0.20/0.30%/side, signal lag 1/2/3 days, pick share 10/20/33%, z lookback 126/252/504, rebalance weekday Mon..Fri,
and raw discount level (D below its 252d mean, not z). Edge = cheap - EW, Sharpe / t per period."""
import os, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore')
import m3_cef_discount as M
from lib import stats
R, D = M.R, M.D
def sleeve(cost=0.001, lag=1, share=0.2, lb=252, wd=4, raw=False):
    if raw: sig = (D - D.rolling(lb, min_periods=int(lb * .8)).mean()).shift(lag)
    else: sig = ((D - D.rolling(lb, min_periods=int(lb * .8)).mean()) / D.rolling(lb, min_periods=int(lb * .8)).std()).shift(lag)
    idx = R.index; days = pd.Series(idx, index=idx)
    reb = set(days[days.dt.weekday == wd]) if wd < 5 else set(days.groupby(idx.to_period('W-FRI')).last())
    W = np.zeros((len(idx), R.shape[1])); E = W.copy(); cur = np.zeros(R.shape[1]); cure = cur.copy()
    S = sig.values
    for i, d in enumerate(idx):
        if d in reb:
            s = S[i]; ok = ~np.isnan(s)
            if ok.sum() >= 20:
                k = max(1, int(ok.sum() * share)); order = np.where(ok)[0][np.argsort(s[ok])[:k]]
                cur = np.zeros(R.shape[1]); cur[order] = 1 / k; cure = np.where(ok, 1 / ok.sum(), 0)
        W[i] = cur; E[i] = cure
    Rv = R.fillna(0).values
    g = (np.vstack([np.zeros(R.shape[1]), W[:-1]]) * Rv).sum(1) - cost * np.abs(np.diff(W, axis=0, prepend=0)).sum(1)
    e = (np.vstack([np.zeros(R.shape[1]), E[:-1]]) * Rv).sum(1) - cost * np.abs(np.diff(E, axis=0, prepend=0)).sum(1)
    return pd.Series(g - e, index=idx), pd.Series(g, index=idx)
rows = []
def add(name, **kw):
    edge, _ = sleeve(**kw)
    r = dict(variant=name)
    for per, a, b in [('06-15', '2006', '2015'), ('16-26', '2016', '2026'), ('16-26 ex2020', '2016', '2026')]:
        x = edge.loc[a:b]
        if 'ex2020' in per: x = x[x.index.year != 2020]
        s = stats(x); r[per + ' sh'] = s['sharpe']; r[per + ' t'] = s['t']
    rows.append(r); print(r, flush=True)
add('base W fri, 0.10%, lag1, 20%, lb252')
for c in [0.002, 0.003]: add(f'cost {c*100:.2f}%', cost=c)
for l in [2, 3]: add(f'lag {l}', lag=l)
for sh in [0.1, 0.33]: add(f'share {sh}', share=sh)
for lb in [126, 504]: add(f'lookback {lb}', lb=lb)
for wd in range(4): add(f'weekday {wd}', wd=wd)
add('raw discount gap (not z)', raw=True)
T = pd.DataFrame(rows); print(T.to_string())
open('m3_cef_robust.md', 'w').write('# CEF discount weekly sleeve - robustness (17 Dec 2026, run N)\n\n' + __doc__ + '\n\n' + T.to_markdown(index=False) + '\n')
