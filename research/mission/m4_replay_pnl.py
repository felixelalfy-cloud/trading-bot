"""P&L of the LIVE engine code's holdings 2023-2026 (from m4_replay.py + m4_replay_pead.py) (13 Dec 2026, worker).
Weights as live: mrd 1/3 each, rot 0.5, tme 0.5, auct -0.5 (SPTL), PEAD 10% strong / 5% weak. Position after day D's
close earns D -> D+1 (dividend-adjusted closes). Cost 3 bp per side on every weight change. No gross cap applied (reported).
This is 'what the paper account would have made with today's code', an in-sample yardstick for M4 (rules were fit partly on it)."""
import numpy as np, pandas as pd, yfinance as yf
core = pd.read_pickle('/tmp/claude-0/core_hold.pkl'); pe = pd.read_pickle('/tmp/claude-0/pead_hold.pkl')
raw = pd.read_pickle('/tmp/claude-0/pead_px.pkl')
cx = yf.download(['QQQ', 'SMH', 'XLK', 'TLT', 'IAU', 'VGLT', 'SPTL', 'SPY'], start='2022-12-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
px = pd.concat([cx, raw['Adj Close'].drop(columns=['SPY'], errors='ignore')], axis=1)
px = px.loc[:, ~px.columns.duplicated()]
ret = px.pct_change().shift(-1)            # return from D close to D+1 close, indexed by D
W = {}
for D, h in core.items():
    w = {}
    for sid, s in h:
        w[s] = w.get(s, 0) + {'mrd': 1 / 3, 'rot': 0.5, 'tme': 0.5, 'auct': -0.5}[sid]
    for s, (sid, f) in pe.get(D, {}).items(): w[s] = w.get(s, 0) + (f or 0.1)
    W[pd.Timestamp(D)] = w
Wd = pd.DataFrame(W).T.fillna(0.0).sort_index()
R = ret.reindex(index=Wd.index, columns=Wd.columns).fillna(0.0)
sleeve_of = lambda s: 'mrd' if s in ('QQQ', 'SMH', 'XLK') else 'rot' if s in ('TLT', 'IAU') else 'tme' if s == 'VGLT' else 'auct' if s == 'SPTL' else 'pead'
cost = Wd.diff().abs().fillna(Wd.abs()) * 0.0003
gross_day = (Wd * R - cost).sum(axis=1)
eq = (1 + gross_day).cumprod()
def stats(x):
    n = len(x); cagr = (1 + x).prod() ** (252 / n) - 1; sh = x.mean() / x.std() * np.sqrt(252)
    e = (1 + x).cumprod(); dd = (e / e.cummax() - 1).min(); return cagr, sh, dd, x.mean() / x.std() * np.sqrt(n)
rows = []
q = ret['QQQ'].reindex(Wd.index).fillna(0)
for nm, x in [('engine (live code)', gross_day), ('QQQ buy&hold', q)]:
    for per in ['2023', '2024', '2025', '2026', 'all']:
        y = x if per == 'all' else x.loc[per]
        c, s, d, t = stats(y); rows.append(dict(series=nm, period=per, ret_pct=round(((1 + y).prod() - 1) * 100, 1) if per != 'all' else round(c * 100, 1), sharpe=round(s, 2), maxdd_pct=round(d * 100, 1), t=round(t, 2)))
by = {}
for sl in ['mrd', 'rot', 'tme', 'auct', 'pead']:
    cols = [c for c in Wd.columns if sleeve_of(c) == sl]
    x = (Wd[cols] * R[cols] - cost[cols]).sum(axis=1); by[sl] = dict(sleeve=sl, pnl_pct_per_yr=round(x.mean() * 252 * 100, 2), sharpe=round(x.mean() / x.std() * np.sqrt(252), 2) if x.std() > 0 else 0)
beta = np.cov(gross_day, q)[0, 1] / q.var(); alpha = (gross_day - beta * q).mean() * 252
a_t = (gross_day - beta * q).mean() / (gross_day - beta * q).std() * np.sqrt(len(q))
o = pd.DataFrame(rows).to_markdown(index=False); o2 = pd.DataFrame(by.values()).to_markdown(index=False)
g = Wd.abs().sum(axis=1)
extra = f'Beta to QQQ {beta:.2f}, alpha {alpha*100:+.1f}%/yr (t {a_t:.2f}). Gross exposure: median {g.median():.2f}x, max {g.max():.2f}x, days > 1.9x: {(g > 1.9).sum()}.'
print(o); print(o2); print(extra)
open('m4_replay_pnl.md', 'w').write('# Engine P&L from the live code replay 2023-26 (13 Dec 2026)\n\n' + __doc__ + '\n\n' + o + '\n\nPer sleeve (cost included):\n\n' + o2 + '\n\n' + extra + '\n')
