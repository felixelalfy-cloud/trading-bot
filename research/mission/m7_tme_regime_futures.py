"""13 Dec 2026 (worker, M7): tme on 1 5YY contract only when the 5y yield fell over the prior 63 days (m3_tme_regime2) vs every
month. Daily path on 1,150 USD: USD/yr, max DD, worst 12m, per era. (At the entry close the live yield is known.)"""
import pandas as pd, numpy as np
y = pd.to_numeric(pd.read_csv('fred_DGS5.csv', index_col=0, parse_dates=True).iloc[:, 0], errors='coerce').dropna(); y = y[y.index >= '1985-01-01']
ix = y.index; d = y.diff().fillna(0) * 100
rows = []
for rule in ['every month', 'only after falling yields']:
    pos = pd.Series(0.0, ix); cost = pd.Series(0.0, ix)
    for _, g in pd.Series(ix, ix).groupby([ix.year, ix.month]):
        if len(g) < 10: continue
        e, x = ix.get_loc(g.iloc[-4]), ix.get_loc(g.iloc[-1])
        if e < 63: continue
        if rule != 'every month' and y.iloc[e] - y.iloc[e - 63] > 0: continue
        pos.iloc[e + 1:x + 1] = -1; cost.iloc[e + 1] += 3.7
    p = pos * d * 10 - cost
    for a, b in [('1986', '2005'), ('2006', '2026'), ('2020', '2026')]:
        q = p.loc[a:b]; eq = 1150 + q.cumsum(); dd = (eq - eq.cummax()).min(); r12 = q.rolling(252).sum().min()
        rows.append(dict(rule=rule, period=f'{a}-{b}', trades=int((cost.loc[a:b] > 0).sum()), usd_yr=round(q.sum() / (len(q) / 252)),
                         sharpe=round(q.mean() / q.std() * np.sqrt(252), 2), max_dd=round(dd), worst_12m=round(r12), cap_dd25=round(-dd / 0.25, -2)))
D = pd.DataFrame(rows); print(D.to_string())
open('m7_tme_regime_futures.md', 'w').write("# M7: tme on 1 5YY, every month vs only after falling yields (13 Dec 2026)\n\n" + D.to_markdown(index=False) + "\n")
