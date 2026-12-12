"""tme vs repo funding tightness (12 Dec 2026, worker): SOFR minus EFFR (NY Fed API) on the day before the month-end window
(day -4) vs the window's 5y/10y yield change (FRED). 2018-04..2026. Idea: when repo is tight, dealers can't warehouse the
month-end duration demand -> bigger price move? Expectation only (n ~ 100 months)."""
import json, numpy as np, pandas as pd
ld = lambda p, k: pd.Series({pd.Timestamp(x['effectiveDate']): float(x['percentRate']) for x in json.load(open(p))['refRates']}).sort_index()
sp = (ld('/tmp/claude-0/sofr.json', 'SOFR') - ld('/tmp/claude-0/effr.json', 'EFFR')).dropna() * 100
rows = []
for n in ['DGS5', 'DGS10']:
    y = pd.to_numeric(pd.read_csv(f'fred_{n}.csv', index_col=0, parse_dates=True).iloc[:, 0], errors='coerce').dropna(); y = y[y.index >= '2018-04-01']
    ix = y.index; d = y.diff() * 100; ev = []
    for _, g in pd.Series(ix, ix).groupby([ix.year, ix.month]):
        if len(g) < 18: continue
        s = sp[:g.iloc[-4]]
        if not len(s): continue
        ev.append(dict(ch=d.loc[g.iloc[-3:]].sum(), spread=s.iloc[-1]))
    E = pd.DataFrame(ev); E['tercile'] = pd.qcut(E.spread.rank(method='first'), 3, labels=['loose', 'mid', 'tight'])
    for k, g in E.groupby('tercile', observed=True):
        rows.append(dict(yld=n, funding=k, months=len(g), spread_bp=round(g.spread.mean(), 1), mean_bp=round(g.ch.mean(), 2), t=round(g.ch.mean() / g.ch.std() * np.sqrt(len(g)), 2)))
print(pd.DataFrame(rows).to_markdown(index=False))
