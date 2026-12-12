"""ROT sleeve (TLT/GLD by 126-day return if > 0, month-end, 0.03%/side; GLD as IAU proxy) by macro regime 2005-2026
(12 Dec 2026, worker): CPI y/y (2-month lag) and Fed balance-sheet 13-week change. Expectation-setting only."""
import numpy as np, pandas as pd, yfinance as yf
rd = lambda p: pd.to_numeric(pd.read_csv(p, index_col=0, parse_dates=True).iloc[:, 0], errors='coerce').dropna()
C = yf.download(['TLT', 'GLD'], start='2004-06-01', end='2026-12-12', auto_adjust=True, progress=False)['Close'].dropna()
idx = C.index; mom = C / C.shift(126) - 1
me = pd.Series(idx, index=idx).groupby(idx.to_period('M')).transform('max') == idx
W = pd.DataFrame(0.0, index=idx, columns=C.columns); cur = {'TLT': 0.0, 'GLD': 0.0}
for d in idx:
    if me[d]:
        m = mom.loc[d].dropna(); m = m[m > 0]; cur = {'TLT': 0.0, 'GLD': 0.0}
        if len(m): cur[m.idxmax()] = 1.0
    W.loc[d] = cur
r = ((W.shift(1) * C.pct_change()).sum(axis=1) - W.diff().abs().sum(axis=1) * 0.0003).loc['2005-06':]
cpi = rd('/tmp/claude-0/fred_CPIAUCSL.csv').pct_change(12); cpi.index = cpi.index + pd.DateOffset(months=2); inf = cpi.reindex(r.index, method='ffill')
w = rd('/tmp/claude-0/fred_WALCL.csv'); w.index += pd.Timedelta(days=1); bs = (w / w.shift(13) - 1).reindex(r.index, method='ffill')
rows = []
for nm, lab in [('CPI y/y < 2%', inf < 0.02), ('CPI 2-3%', (inf >= 0.02) & (inf <= 0.03)), ('CPI > 3%', inf > 0.03),
                ('Fed BS growing', bs > 0.01), ('Fed BS flat', bs.abs() <= 0.01), ('Fed BS shrinking', bs < -0.01)]:
    x = r[lab.fillna(False)]; inv = W.shift(1).loc[x.index].sum(axis=1).mean()
    rows.append(dict(regime=nm, days=len(x), ret_pct_yr=round(x.mean() * 252 * 100, 1), sharpe=round(x.mean() / x.std() * np.sqrt(252), 2), invested=round(inv, 2)))
print(pd.DataFrame(rows).to_markdown(index=False))
