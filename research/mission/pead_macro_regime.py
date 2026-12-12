"""PEAD live-rule events (gap >= 5%, held, beat; pead_events_wide.csv, 2004-2026) by macro regime (12 Dec 2026, worker):
40-day excess vs SPY by CPI y/y (2-month lag) and Fed balance-sheet 13-week change. Expectation only."""
import numpy as np, pandas as pd
rd = lambda p: pd.to_numeric(pd.read_csv(p, index_col=0, parse_dates=True).iloc[:, 0], errors='coerce').dropna()
e = pd.read_csv('pead_events_wide.csv', parse_dates=['day']); e = e[(e.gap >= 5) & e.held.astype(bool) & (e.surprise > 0)].dropna(subset=['x40'])
cpi = rd('/tmp/claude-0/fred_CPIAUCSL.csv').pct_change(12); cpi.index = cpi.index + pd.DateOffset(months=2)
w = rd('/tmp/claude-0/fred_WALCL.csv'); w.index += pd.Timedelta(days=1); bs = w / w.shift(13) - 1
e['inf'] = cpi.reindex(e.day, method='ffill').values; e['bs'] = bs.reindex(e.day, method='ffill').values
rows = []
for nm, m in [('CPI < 2%', e.inf < 0.02), ('CPI 2-3%', (e.inf >= 0.02) & (e.inf <= 0.03)), ('CPI > 3%', e.inf > 0.03),
              ('BS growing', e.bs > 0.01), ('BS flat', e.bs.abs() <= 0.01), ('BS shrinking', e.bs < -0.01)]:
    x = e[m]; g = x.groupby(x.day.dt.to_period('M')).x40.mean()
    rows.append(dict(regime=nm, events=len(x), mean_x40_pct=round(x.x40.mean(), 2), hit=round((x.x40 > 0).mean() * 100), t_month=round(g.mean() / g.std() * np.sqrt(len(g)), 2)))
print(pd.DataFrame(rows).to_markdown(index=False))
