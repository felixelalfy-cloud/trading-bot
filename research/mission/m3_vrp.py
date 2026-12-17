"""Variance risk premium timing (17 Dec 2026, run H). VRP = implied vol (VIX for SPY 1993+, VXN for QQQ 2009+) minus 21d realized vol.
Literature (Bollerslev-Tauchen-Zhou 2009): high VRP -> higher index returns over the next 1-3 months.
Test: (1) next 21d / 63d index return when VRP is above vs below its trailing 252d median (non-overlapping blocks for t);
(2) strategy: hold the index when VRP > trailing median, else SHY-like cash (0%), monthly decision, cost 0.03%/side, vs buy & hold.
Halves: SPY 1994-2008 / 2009-2026 (first half never used in this repo for VRP), QQQ 2010-2017 / 2018-2026."""
import os, io, numpy as np, pandas as pd, yfinance as yf, requests
HERE = os.path.dirname(os.path.abspath(__file__))
def cboe(n):
    t = requests.get(f"https://cdn.cboe.com/api/global/us_indices/daily_prices/{n}_History.csv", timeout=30).text
    d = pd.read_csv(io.StringIO(t)); d.columns = [c.upper() for c in d.columns]
    return pd.Series(pd.to_numeric(d['CLOSE'], errors='coerce').values, index=pd.to_datetime(d['DATE'])).sort_index().dropna() / 100
px = yf.download(['SPY', 'QQQ'], start='1993-01-01', auto_adjust=True, progress=False)['Close']
out = ['# Variance risk premium timing (17 Dec 2026, run H)\n', 'VRP = implied - 21d realized vol; HIGH = above trailing 252d median at the decision close.\n',
       '| index | half | 21d fwd hi % | lo % | t | 63d fwd hi % | lo % | t | timing Sharpe | B&H Sharpe | timing CAGR | B&H CAGR | timing DD | B&H DD |', '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
tt = lambda a, b: (a.mean() - b.mean()) / np.sqrt(a.var() / len(a) + b.var() / len(b))
def st(r):
    eq = (1 + r).cumprod(); return r.mean() / r.std() * np.sqrt(252), eq.iloc[-1] ** (252 / len(r)) - 1, (eq / eq.cummax() - 1).min()
for sym, iv, halves in [('SPY', 'VIX', [('1994', '2008'), ('2009', '2026')]), ('QQQ', 'VXN', [('2010', '2017'), ('2018', '2026')])]:
    p = px[sym].dropna(); r = p.pct_change()
    vrp = (cboe(iv).reindex(p.index).ffill() - r.rolling(21).std() * np.sqrt(252))
    hi = vrp > vrp.rolling(252, min_periods=200).median()
    me = pd.Series(p.index, index=p.index).groupby(p.index.to_period('M')).transform('max') == p.index
    pos = hi.where(me).ffill().shift(1).fillna(False).astype(float)
    strat = pos * r - pos.diff().abs().fillna(0) * 0.0003
    for lo, hy in halves:
        sl = slice(lo, hy + '-12-31')
        cells = []
        for h in [21, 63]:
            f = p.shift(-h) / p - 1; ix = p.loc[sl].index[::h]
            d = pd.DataFrame({'f': f.reindex(ix), 'h': hi.reindex(ix)}).dropna()
            a, b = d[d.h.astype(bool)].f, d[~d.h.astype(bool)].f
            cells += [f'{a.mean()*100:+.2f}', f'{b.mean()*100:+.2f}', f'{tt(a, b):+.2f}']
        s1, s0 = st(strat.loc[sl].dropna()), st(r.loc[sl].dropna())
        out.append(f'| {sym} | {lo}-{hy} | ' + ' | '.join(cells) + f' | {s1[0]:.2f} | {s0[0]:.2f} | {s1[1]*100:.1f}% | {s0[1]*100:.1f}% | {s1[2]*100:.0f}% | {s0[2]*100:.0f}% |')
    out.append(f'- {sym} today: VRP {vrp.iloc[-1]*100:+.1f} pts, median {vrp.rolling(252).median().iloc[-1]*100:+.1f} -> {"HIGH" if hi.iloc[-1] else "LOW"}')
open(os.path.join(HERE, 'm3_vrp.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
