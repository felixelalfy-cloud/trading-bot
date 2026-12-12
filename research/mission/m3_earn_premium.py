"""12 Dec 2026 (worker): earnings announcement premium (Frazzini-Lamont 2007; Barber et al. 2013): stocks earn more in the days
right before/at a scheduled earnings release. Data: real reaction days (pead_events*.csv, 346 large caps, 2004-26), prices
/tmp/claude-0/pead_oc.pkl. Fixed in advance: excess vs SPY for return days -5..-1 (buy close of day -6, sell close of day -1,
i.e. BEFORE the release; no information needed except the date) and -5..0 (hold through the reaction day).
Baseline = same stock any 5-day window (removes survivorship drift). Month-clustered t. Cost 0.10% round trip."""
import numpy as np, pandas as pd
px = pd.read_pickle('/tmp/claude-0/pead_oc.pkl'); C = px['Close']; idx = C.index
R = C.pct_change(); X = R.sub(R['SPY'], axis=0)
E = pd.concat([pd.read_csv(f, parse_dates=['day']) for f in ['pead_events.csv', 'pead_events_wide.csv']]).drop_duplicates(['sym', 'day'])
E = E[E.sym.isin(C.columns)]
base5 = X.rolling(5).sum().mean() ; base6 = X.rolling(6).sum().mean()   # same-stock average of any 5/6-day window
rows = []
for s, g in E.groupby('sym'):
    x = X[s].values
    for d in g.day:
        i = idx.searchsorted(d)
        if i >= len(idx) or idx[i] != d or i < 7: continue
        pre = np.nansum(x[i - 5:i]); thru = np.nansum(x[i - 5:i + 1])
        rows.append(dict(sym=s, day=d, pre=pre - base5[s], thru=thru - base6[s], d1=x[i - 1], d0=x[i]))
D = pd.DataFrame(rows); D['m'] = D.day.dt.to_period('M')
def ct(col, sub):
    m = sub.groupby('m')[col].mean(); return f"{sub[col].mean()*100:+.2f}% (clustered t {m.mean()/m.std()*np.sqrt(len(m)):.2f})"
out = []
for per, a, b in [('2004-12', '2004', '2012'), ('2013-19', '2013', '2019'), ('2020-26', '2020', '2026')]:
    sub = D[(D.day >= a) & (D.day < str(int(b) + 1))]
    out.append(f"| {per} | {len(sub)} | {ct('pre', sub)} | {ct('thru', sub)} | {sub.d1.mean()*1e4:+.0f} bp |")
md = ("# Earnings announcement premium, 346 large caps (12 Dec 2026)\n\nExcess vs SPY minus same-stock average window.\n\n"
      "| period | events | days -5..-1 | days -5..0 | day -1 alone |\n|---|---|---|---|---|\n" + "\n".join(out) + "\n\nCost ~0.10% round trip per trade.\n")
print(md); open('m3_earn_premium.md', 'w').write(md)
