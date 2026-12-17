"""17 Dec 2026 (worker, run N): CEF weekly discount sleeve with REAL-ish costs. Per fund, per day cost = half of the estimated
bid-ask spread (Abdi-Ranaldo 2017 close-high-low estimator, 63-day rolling mean, floor 0.03%) + 0.02% slippage. Also liquid-only:
point-in-time top half by 63d median dollar volume. Edge = cheap - EW (same universe, same cost model)."""
import warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore')
import m3_cef_discount as M
from lib import stats, alpha
raw, R, D = M.raw, M.R, M.D
cols = list(M.OK)
H, L, C, V = [raw[k][cols] for k in ['High', 'Low', 'Close', 'Volume']]
c, eta = np.log(C), (np.log(H) + np.log(L)) / 2
s2 = 4 * (c - eta) * (c - eta.shift(-1))
spread = np.sqrt(s2.clip(lower=0).rolling(63, min_periods=40).mean()).shift(2)  # known before trading
half = (spread / 2).clip(lower=0.0003) + 0.0002
dv = (C * V).rolling(63, min_periods=40).median().shift(1)
print('median est. full spread by year (%):', (spread.median(axis=1).groupby(spread.index.year).median() * 100).round(2).loc[2006:].to_dict())
z = M.z
def sleeve(liquid=False, share=0.2, lb_z=None, wd=4):
    sig = z
    idx = R.index; days = pd.Series(idx, index=idx); reb = set(days.groupby(idx.to_period('W-FRI')).last())
    n = R.shape[1]; W = np.zeros((len(idx), n)); E = W.copy(); cur = np.zeros(n); cure = cur.copy()
    S, DV = sig.values, dv.values
    for i, d in enumerate(idx):
        if d in reb:
            s = S[i]; ok = ~np.isnan(s) & ~np.isnan(DV[i])
            if liquid and ok.sum() >= 20: ok &= DV[i] >= np.nanmedian(np.where(ok, DV[i], np.nan))
            if ok.sum() >= 10:
                k = max(1, int(ok.sum() * share)); order = np.where(ok)[0][np.argsort(s[ok])[:k]]
                cur = np.zeros(n); cur[order] = 1 / k; cure = np.where(ok, 1 / ok.sum(), 0)
        W[i] = cur; E[i] = cure
    Rv, Hc = R.fillna(0).values, half.fillna(0.003).values
    def net(X): return (np.vstack([np.zeros(n), X[:-1]]) * Rv).sum(1) - (np.abs(np.diff(X, axis=0, prepend=0)) * Hc).sum(1)
    g, e = net(W), net(E)
    return pd.Series(g, index=idx), pd.Series(e, index=idx)
q = raw['Adj Close']['QQQ'].pct_change()
rows = []
for name, kw in [('all funds, est. spread cost', {}), ('liquid half, est. spread cost', dict(liquid=True)),
                 ('all, share 33%', dict(share=0.33)), ('liquid, share 33%', dict(liquid=True, share=0.33))]:
    g, e = sleeve(**kw)
    for per, a, b in [('2006-15', '2006', '2015'), ('2016-26', '2016', '2026'), ('2021-26', '2021', '2026')]:
        s, sc, al = stats((g - e).loc[a:b]), stats(g.loc[a:b]), alpha(g.loc[a:b], q.loc[a:b])
        rows.append(dict(variant=name, period=per, edge_cagr=s['cagr'], edge_sharpe=s['sharpe'], edge_t=s['t'], cheap_cagr=sc['cagr'],
                         cheap_sharpe=sc['sharpe'], cheap_dd=sc['maxdd'], alpha_qqq=al['alpha_yr'], alpha_t=al['alpha_t'], beta=al['beta']))
T = pd.DataFrame(rows); print(T.to_string())
open('m3_cef_liquid.md', 'w').write('# CEF weekly discount sleeve with estimated spreads (17 Dec 2026, run N)\n\n' + __doc__ + '\n\n' + T.to_markdown(index=False) + '\n')
