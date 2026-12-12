"""Time out-of-sample check of the regime reading (12 Dec 2026, worker). Pre-registered from m4_engine_regime.md: dip-buy rule
(IBS < 0.3 or RSI2 < 20 above SMA200, held while on) on the S&P 500 index (^GSPC, OHLC) 1966-2005, BEFORE the WALCL era.
Fed balance-sheet proxy: monetary base (FRED BOGMBASE, monthly), 3-month change, 'flat' = |change| <= 1% (same size as 13w WALCL);
CPI y/y with 2-month lag > 3%. Also by CPI alone. Support = lower Sharpe inside the regime in 1966-2005 too."""
import numpy as np, pandas as pd, yfinance as yf
rd = lambda p: pd.to_numeric(pd.read_csv(p, index_col=0, parse_dates=True).iloc[:, 0], errors='coerce').dropna()
P = yf.download('^GSPC', start='1964-01-01', end='2006-01-01', auto_adjust=False, progress=False)
c, h, l = P['Close'].squeeze(), P['High'].squeeze(), P['Low'].squeeze()
ok = (h > l)                                                       # early years may have H = L = C
def rsi2(x):
    d = x.diff(); up = d.clip(lower=0).ewm(alpha=0.5).mean(); dn = (-d.clip(upper=0)).ewm(alpha=0.5).mean(); return 100 - 100 / (1 + up / dn)
ibs = ((c - l) / (h - l)).where(ok)
on = ((ibs < 0.3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float)
r = (on.shift(1) * c.pct_change() - on.diff().abs() * 0.0003).loc['1966':'2005'].dropna()
cpi = rd('/tmp/claude-0/fred_CPIAUCSL.csv').pct_change(12); cpi.index = cpi.index + pd.DateOffset(months=2)
mb = rd('/tmp/claude-0/fred_BOGMBASE.csv'); mb3 = mb / mb.shift(3) - 1; mb3.index = mb3.index + pd.DateOffset(months=1)
inf = cpi.reindex(r.index, method='ffill'); bsx = mb3.reindex(r.index, method='ffill')
print('share of days with H > L:', round(ok.loc['1966':'2005'].mean(), 2))
rows = []
for per, a, b in [('1966-85', '1966', '1985'), ('1986-2005', '1986', '2005')]:
    x = r.loc[a:b]
    for nm, m in [('CPI > 3% & base flat', (inf > 0.03) & (bsx.abs() <= 0.01)), ('CPI > 3%', inf > 0.03), ('base flat', bsx.abs() <= 0.01)]:
        mm = m.loc[a:b].fillna(False); i, o = x[mm], x[~mm]
        if len(i) < 50: rows.append(dict(per=per, regime=nm, days_in=len(i))); continue
        rows.append(dict(per=per, regime=nm, days_in=len(i), sharpe_in=round(i.mean() / i.std() * np.sqrt(252), 2), sharpe_out=round(o.mean() / o.std() * np.sqrt(252), 2)))
print(pd.DataFrame(rows).to_markdown(index=False))
