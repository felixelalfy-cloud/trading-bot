"""13 Dec 2026 (worker, M7): daily path risk per single leg / contract on ~1,150 USD (follow-up to m7_path_risk).
Which ONE-contract leg is the least dangerous for a 1k EUR account? tme on 2YY/5YY/10Y, auct on 30Y/20y(proxy 10Y)."""
import pandas as pd, numpy as np
def fred(n):
    s = pd.read_csv(f'fred_{n}.csv', index_col=0, parse_dates=True).iloc[:, 0]; return pd.to_numeric(s, errors='coerce').dropna()
Y = {n: fred(n) for n in ['DGS2', 'DGS5', 'DGS10', 'DGS30']}
idx = Y['DGS30'].index
for n in Y: idx = idx.intersection(Y[n].index)
idx = idx[idx >= '2006-01-01']; Y = {n: s.reindex(idx) for n, s in Y.items()}
A = pd.to_datetime(pd.read_csv('auction_dates_30y.csv').date)
def leg(kind, n):
    pos = pd.Series(0.0, idx); cost = pd.Series(0.0, idx)
    if kind == 'auct':
        for a in A[A >= '2006-02-01']:
            i = idx.searchsorted(a)
            if i >= len(idx) or idx[i] != a or i < 5: continue
            pos.iloc[i - 4:i + 1] = 1; cost.iloc[i - 4] += 3.7
    else:
        for _, d in pd.Series(idx, idx).groupby([idx.year, idx.month]):
            if len(d) < 6: continue
            e, x = idx.get_loc(d.iloc[-4]), idx.get_loc(d.iloc[-1]); pos.iloc[e + 1:x + 1] = -1; cost.iloc[e + 1] += 3.7
    return pos * Y[n].diff().fillna(0) * 1000 - cost
CAP = 1150.0; rows = []
rng = np.random.default_rng(7)
for kind, n in [('tme', 'DGS2'), ('tme', 'DGS5'), ('tme', 'DGS10'), ('auct', 'DGS30'), ('auct', 'DGS10')]:
    p = leg(kind, n); eq = CAP + p.cumsum(); dd = (eq - eq.cummax()).min(); r12 = p.rolling(252).sum()
    mon = p.groupby([p.index.year, p.index.month]).sum().values; B = rng.choice(mon, size=(20000, 12)).sum(1)
    yrs = (len(p) / 252)
    rows.append(dict(leg=kind, contract={'DGS2': '2YY', 'DGS5': '5YY', 'DGS10': '10Y', 'DGS30': '30Y'}[n], usd_yr=round(p.sum() / yrs),
                     usd_yr_2020_26=round(p.loc['2020':].sum() / (len(p.loc['2020':]) / 252)), max_dd_usd=round(dd),
                     max_dd_pct=f"{dd / CAP:.0%}", worst_12m=round(r12.min()), worst_day=round(p.min()),
                     sharpe=round(p.mean() / p.std() * np.sqrt(252), 2), p_loss25=f"{(B < -0.25 * CAP).mean():.1%}",
                     cap_for_dd25=round(-dd / 0.25, -2)))
D = pd.DataFrame(rows); print(D.to_string())
open('m7_path_legs.md', 'w').write("# M7: daily path risk per single leg, 1 contract, start 1,150 USD, 2006-26 (13 Dec 2026)\n\n" + D.to_markdown(index=False) +
  "\n\ncap_for_dd25 = account size (USD) at which the 2006-26 max drawdown would have been 25%. p_loss25 = bootstrap chance of losing >25% of 1,150 in a year.\n")
