"""PEAD x insider buying (12 Dec 2026, worker). Does a PEAD-rule event (gap >= 5%, held, beat) do better when officers/directors
bought shares in the 120 days BEFORE the reaction day (SEC Form 4, code P, filed before the day)? And do insider SALES
clusters hurt? Uses pead_events_wide.csv (all 346+239 names, x40 = 40-day excess vs SPY in %) and the SEC data set.
Periods 2006-15 / 2016-26. Rule fixed in advance; decision: a filter only if better in both periods with diff t >= 2."""
import numpy as np, pandas as pd
e = pd.read_csv('pead_events_wide.csv', parse_dates=['day'])
e = e[(e.gap >= 5) & e.held.astype(bool) & (e.surprise > 0) & (e.day >= '2006-05-01') & (e.day <= '2026-03-31')].dropna(subset=['x40'])
d = pd.read_csv('/tmp/claude-0/insider_buys.csv.gz', dtype=str)
d['fd'] = pd.to_datetime(d.FILING_DATE, errors='coerce'); d['value'] = pd.to_numeric(d.value, errors='coerce')
d['sym'] = d.ISSUERTRADINGSYMBOL.astype(str).str.upper().str.strip().str.replace('.', '-', regex=False)
d = d[d.RPTOWNER_RELATIONSHIP.fillna('').str.contains('Officer|Director') & d.sym.isin(e.sym.unique())]
g = d.groupby(['sym', 'fd']).value.sum().reset_index()
def ins(r):
    x = g[(g.sym == r.sym) & (g.fd < r.day) & (g.fd >= r.day - pd.Timedelta(days=120))]
    return x.value.sum()
e['ins_val'] = e.apply(ins, axis=1); e['ins'] = e.ins_val >= 50_000
e['per'] = np.where(e.day.dt.year <= 2015, '2006-15', '2016-26'); e['mon'] = e.day.dt.to_period('M')
rows = []
for per in ['2006-15', '2016-26']:
    x = e[e.per == per]
    for lab, y in [('insider bought >= 50k in prior 120d', x[x.ins]), ('no insider buy', x[~x.ins])]:
        rows.append(dict(per=per, group=lab, n=len(y), mean_x40=round(y.x40.mean(), 2), med_x40=round(y.x40.median(), 2), hit=round((y.x40 > 0).mean() * 100)))
    a, b = x[x.ins].x40, x[~x.ins].x40
    rows.append(dict(per=per, group='diff t', n=np.nan, mean_x40=round((a.mean() - b.mean()) / np.sqrt(a.var() / len(a) + b.var() / len(b)), 2) if len(a) > 2 else np.nan))
print(pd.DataFrame(rows).to_markdown(index=False))
