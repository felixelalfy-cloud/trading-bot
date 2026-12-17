"""17 Dec 2026 (worker, run O): can MRD go real via a German neo-broker with zero commission and evening trading?
Route: Scalable PRIME+ (4.99 EUR/month; ETF orders >= 250 EUR on EIX cost 0; EIX/gettex quote until 22:00 Berlin = after the
US 15:50 decision at 21:50 Berlin). Cost model per side = half spread only (unknown at 21:50: grid 0.02/0.04/0.06/0.08%), plus
60 EUR/yr subscription. Trade Republic (1 EUR/order, LS Exchange to 23:00) for comparison. Signal = live MRD rule on QQQ/SMH/XLK
(UCITS twins assumed to track; EUR/USD ignored). Each round trip = 2 sides; held days use the engine's exit (1 day in practice).
Pass rule: unseen 2006-15 Sharpe >= 0.8 and beats QQQ b&h (0.62)."""
import os, numpy as np, pandas as pd, yfinance as yf
H = os.path.dirname(os.path.abspath(__file__))
px = yf.download(['QQQ', 'SMH', 'XLK'], start='2004-01-01', end='2026-12-17', auto_adjust=True, progress=False)
C, Hh, L = px['Close'], px['High'], px['Low']
def rsi2(c):
    d = c.diff(); au = d.clip(lower=0).ewm(alpha=.5, adjust=False).mean(); ad = (-d.clip(upper=0)).ewm(alpha=.5, adjust=False).mean()
    return 100 - 100 / (1 + au / ad)
legs = {}
for s in C.columns:
    c = C[s]; ibs = (c - L[s]) / (Hh[s] - L[s]).replace(0, np.nan)
    on = (ibs < 0.3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))
    legs[s] = (on.astype(float), c.pct_change().shift(-1))
def run(syms, acct, hs, fixed_eur, per_order_eur=0.0):
    rs = []
    for s in syms:
        on, nxt = legs[s]
        # entries/exits: a position change each time 'on' flips; consecutive signal days stay in (no extra cost)
        flips = on.diff().abs().fillna(on)
        size = acct / len(syms)
        cost = flips * (hs + per_order_eur / size)
        rs.append(on * nxt - cost)
    r = pd.concat(rs, axis=1).mean(axis=1) - fixed_eur / acct / 252
    return r
def st(r):
    r = r.dropna(); return r.mean() / r.std() * np.sqrt(252), ((1 + r).prod() ** (252 / len(r)) - 1) * 100
rows = []
for acct in [1000, 3000, 5000, 10000]:
    for name, syms in [('QQQ', ['QQQ']), ('QQQ+SMH+XLK', ['QQQ', 'SMH', 'XLK'])]:
        for hs in [0.0002, 0.0004, 0.0006, 0.0008]:
            r = run(syms, acct, hs, 59.88)
            a, b = st(r['2006':'2015']); c2, d2 = st(r['2016':'2026'])
            rows.append(dict(broker='Scalable PRIME+', acct_eur=acct, syms=name, half_spread_pct=hs*100, sharpe_06_15=round(a, 2),
                             cagr_06_15=round(b, 1), sharpe_16_26=round(c2, 2), cagr_16_26=round(d2, 1)))
        r = run(syms, acct, 0.0004, 0.0, per_order_eur=1.0)
        a, b = st(r['2006':'2015']); c2, d2 = st(r['2016':'2026'])
        rows.append(dict(broker='Trade Republic', acct_eur=acct, syms=name, half_spread_pct=0.04, sharpe_06_15=round(a, 2),
                         cagr_06_15=round(b, 1), sharpe_16_26=round(c2, 2), cagr_16_26=round(d2, 1)))
df = pd.DataFrame(rows)
q = C['QQQ'].pct_change()
qa, qb = st(q['2006':'2015']); qc, qd = st(q['2016':'2026'])
n_rt = {s: legs[s][0].diff().clip(lower=0).loc['2006':].sum() / 21 for s in C.columns}
txt = '\n'.join(['# MRD via a zero-commission neo-broker (Scalable PRIME+) vs Trade Republic\n', __doc__.split('\n', 1)[1], '',
                 df.to_markdown(index=False), '',
                 f'QQQ buy & hold Sharpe {qa:.2f} / {qc:.2f}, CAGR {qb:.1f} / {qd:.1f}% (06-15 / 16-26). Round trips per year: '
                 + ', '.join(f'{k} {v:.0f}' for k, v in n_rt.items()), ''])
print(txt); open(os.path.join(H, 'm7_mrd_neobroker.md'), 'w').write(txt + '\n')
