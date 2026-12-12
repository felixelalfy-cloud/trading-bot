"""MRD (live rule, QQQ/SMH/XLK equal thirds, held while on, 0.03%/side) by macro regime (12 Dec 2026, worker):
CPI y/y (2-month lag) < 2% / 2-3% / > 3%, and Fed balance sheet 13-week change (growing / flat / shrinking, from 2003).
Annualized return and Sharpe of the MRD day-returns inside each regime, 2000-2026. Expectation-setting only."""
import numpy as np, pandas as pd, yfinance as yf
rd = lambda p: pd.to_numeric(pd.read_csv(p, index_col=0, parse_dates=True).iloc[:, 0], errors='coerce').dropna()
P = yf.download(['QQQ', 'SMH', 'XLK'], start='1999-01-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L = P['Close'], P['High'], P['Low']
def rsi2(c):
    d = c.diff(); up = d.clip(lower=0).ewm(alpha=0.5).mean(); dn = (-d.clip(upper=0)).ewm(alpha=0.5).mean(); return 100 - 100 / (1 + up / dn)
W = pd.DataFrame({s: (((C[s] - L[s]) / (H[s] - L[s]) < 0.3) | ((rsi2(C[s]) < 20) & (C[s] > C[s].rolling(200).mean()))).astype(float) / 3 for s in C})
r = (W.shift(1) * C.pct_change()).sum(axis=1) - W.diff().abs().sum(axis=1) * 0.0003
r = r.loc['2000':]
cpi = rd('/tmp/claude-0/fred_CPIAUCSL.csv').pct_change(12); cpi.index = cpi.index + pd.DateOffset(months=2)
inf = cpi.reindex(r.index, method='ffill')
w = rd('/tmp/claude-0/fred_WALCL.csv'); w.index += pd.Timedelta(days=1); bs = (w / w.shift(13) - 1).reindex(r.index, method='ffill')
rows = []
for nm, lab in [('CPI y/y < 2%', inf < 0.02), ('CPI 2-3%', (inf >= 0.02) & (inf <= 0.03)), ('CPI > 3%', inf > 0.03),
                ('Fed BS growing', bs > 0.01), ('Fed BS flat', bs.abs() <= 0.01), ('Fed BS shrinking', bs < -0.01)]:
    x = r[lab.fillna(False)]
    rows.append(dict(regime=nm, days=len(x), ret_pct_yr=round(x.mean() * 252 * 100, 1), sharpe=round(x.mean() / x.std() * np.sqrt(252), 2)))
print(pd.DataFrame(rows).to_markdown(index=False))
