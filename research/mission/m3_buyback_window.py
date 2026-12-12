"""Corporate buyback blackout calendar (12 Dec 2026, worker). Idea (sell-side lore): S&P 500 firms stop buybacks from ~2 weeks
before quarter end until ~2 days after their earnings report; the 'open window' (roughly trading day +15 .. +45 of a quarter,
after most reports) should have stronger, steadier equity returns. Rule fixed in advance:
  blackout = last 10 trading days of a quarter + first 14 trading days of the next; open = trading days 15..45 of the quarter.
SPY / QQQ / RSP close-to-close, periods 1995-2010 (buybacks smaller) / 2011-26 (buybacks huge). Pass = open > rest, t >= 2 in 2011-26
and same sign earlier; then a long-only sleeve (open window only) must beat SPY Sharpe after costs."""
import numpy as np, pandas as pd, yfinance as yf
px = yf.download(['SPY', 'QQQ', 'RSP'], start='1994-01-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
idx = px['SPY'].dropna().index
q = pd.Series(idx.to_period('Q'), index=idx)
pos = q.groupby(q).cumcount() + 1                     # trading day of quarter, 1-based
n = q.groupby(q).transform('size'); back = n - pos + 1     # 1 = last day of quarter
lab = pd.Series('mid', index=idx)
lab[(back <= 10) | (pos <= 14)] = 'blackout'
lab[(pos >= 15) & (pos <= 45)] = 'open'
rows = []
for s in ['SPY', 'QQQ', 'RSP']:
    r = px[s].pct_change().reindex(idx)
    for per, a, b in [('1995-10', '1995', '2010'), ('2011-26', '2011', '2026')]:
        x = r.loc[a:b].dropna(); L = lab.reindex(x.index)
        for g in ['open', 'blackout', 'mid']:
            i, o = x[L == g], x[L != g]
            if len(i) < 50: continue
            se = np.sqrt(i.var() / len(i) + o.var() / len(o))
            rows.append(dict(sym=s, per=per, group=g, n=len(i), bp=round(i.mean() * 1e4, 1), rest_bp=round(o.mean() * 1e4, 1),
                             diff_t=round((i.mean() - o.mean()) / se, 2), vol_bp=round(i.std() * 1e4)))
t = pd.DataFrame(rows); print(t.to_markdown(index=False))
# sleeve: SPY only in the open window (0.03%/side at each switch) vs SPY buy & hold
r = px['SPY'].pct_change().reindex(idx).fillna(0); inw = (lab == 'open').astype(float).shift(1).fillna(0)
cost = inw.diff().abs().fillna(0) * 0.0003
sl = r * inw - cost
out = []
for per, a, b in [('1995-10', '1995', '2010'), ('2011-26', '2011', '2026')]:
    for nm, z in [('open-window SPY', sl), ('SPY b&h', r)]:
        z = z.loc[a:b]; out.append(dict(per=per, what=nm, cagr=round(((1 + z).prod() ** (252 / len(z)) - 1) * 100, 1),
                                        sharpe=round(z.mean() / z.std() * np.sqrt(252), 2), exposure=round((inw.loc[a:b]).mean(), 2)))
print(); print(pd.DataFrame(out).to_markdown(index=False))
