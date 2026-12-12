"""Sensitivity of the 'today's regime is weak for MRD' reading (m4_engine_regime.md) to the thresholds (12 Dec 2026, worker).
MRD day returns 2006-26 (live rule) inside 'CPI y/y > c' AND '|Fed BS 13w change| <= b' for a grid of c and b."""
import numpy as np, pandas as pd, yfinance as yf
rd = lambda p: pd.to_numeric(pd.read_csv(p, index_col=0, parse_dates=True).iloc[:, 0], errors='coerce').dropna()
P = yf.download(['QQQ', 'SMH', 'XLK'], start='2004-06-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L = P['Close'], P['High'], P['Low']
def rsi2(c):
    d = c.diff(); up = d.clip(lower=0).ewm(alpha=0.5).mean(); dn = (-d.clip(upper=0)).ewm(alpha=0.5).mean(); return 100 - 100 / (1 + up / dn)
W = pd.DataFrame({s: (((C[s] - L[s]) / (H[s] - L[s]) < 0.3) | ((rsi2(C[s]) < 20) & (C[s] > C[s].rolling(200).mean()))).astype(float) / 3 for s in C})
r = ((W.shift(1) * C.pct_change()).sum(axis=1) - W.diff().abs().sum(axis=1) * 0.0003).loc['2006':]
cpi = rd('/tmp/claude-0/fred_CPIAUCSL.csv').pct_change(12); cpi.index = cpi.index + pd.DateOffset(months=2); inf = cpi.reindex(r.index, method='ffill')
w = rd('/tmp/claude-0/fred_WALCL.csv'); w.index += pd.Timedelta(days=1); bs = (w / w.shift(13) - 1).reindex(r.index, method='ffill')
rows = []
for c in (0.025, 0.03, 0.035):
    for b in (0.005, 0.01, 0.02):
        m = (inf > c) & (bs.abs() <= b); x = r[m.fillna(False)]; o = r[~m.fillna(False)]
        rows.append(dict(cpi_gt=c, bs_abs_le=b, days=len(x), sharpe_in=round(x.mean() / x.std() * np.sqrt(252), 2), sharpe_out=round(o.mean() / o.std() * np.sqrt(252), 2),
                         years=len(set(x.index.year))))
print(pd.DataFrame(rows).to_markdown(index=False))
