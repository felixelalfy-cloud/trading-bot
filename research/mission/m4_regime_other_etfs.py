"""Pre-registered check (12 Dec 2026, worker; rule set BEFORE looking: gate = CPI y/y > 3% AND |Fed BS 13w change| <= 1%, the
m4_engine_regime.md definition): is the MRD weakness in that regime visible on ETFs that were never in the MRD universe?
MRD rule per ETF (IBS < 0.3 or RSI2 < 20 above SMA200, held while on), 2006-26, Sharpe inside vs outside the regime.
Support = inside < outside for most ETFs AND the pooled difference negative."""
import numpy as np, pandas as pd, yfinance as yf
rd = lambda p: pd.to_numeric(pd.read_csv(p, index_col=0, parse_dates=True).iloc[:, 0], errors='coerce').dropna()
S = ['SPY', 'DIA', 'IWM', 'MDY', 'EFA', 'EWJ', 'EWG', 'EWU', 'EEM', 'XLF', 'XLI', 'XLV']
P = yf.download(S, start='2004-06-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L = P['Close'], P['High'], P['Low']
def rsi2(c):
    d = c.diff(); up = d.clip(lower=0).ewm(alpha=0.5).mean(); dn = (-d.clip(upper=0)).ewm(alpha=0.5).mean(); return 100 - 100 / (1 + up / dn)
cpi = rd('/tmp/claude-0/fred_CPIAUCSL.csv').pct_change(12); cpi.index = cpi.index + pd.DateOffset(months=2)
w = rd('/tmp/claude-0/fred_WALCL.csv'); w.index += pd.Timedelta(days=1); bs = w / w.shift(13) - 1
rows = []; pool_in, pool_out = [], []
for s in S:
    c = C[s].dropna(); on = ((((c - L[s]) / (H[s] - L[s])) < 0.3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float)
    r = (on.shift(1) * c.pct_change() - on.diff().abs() * 0.0003).loc['2006':].dropna()
    m = ((cpi.reindex(r.index, method='ffill') > 0.03) & (bs.reindex(r.index, method='ffill').abs() <= 0.01)).fillna(False)
    i, o = r[m], r[~m]; pool_in.append(i); pool_out.append(o)
    rows.append(dict(etf=s, sharpe_in=round(i.mean() / i.std() * np.sqrt(252), 2), sharpe_out=round(o.mean() / o.std() * np.sqrt(252), 2), in_lower=bool(i.mean() / i.std() < o.mean() / o.std())))
t = pd.DataFrame(rows); print(t.to_markdown(index=False))
print(f"\nETFs with lower in-regime Sharpe: {t.in_lower.sum()} of {len(t)}; median Sharpe in {t.sharpe_in.median():.2f} vs out {t.sharpe_out.median():.2f}")
