"""M7 (12 Dec 2026, worker): which Nasdaq-100 UCITS ETF tracks best? Annualized return of each Xetra ETF (auto-adjusted for
distributions) vs QQQ converted to EUR (QQQ / EURUSD), common dates, last 5 and ~8 years. Note: QQQ pays US withholding-free
dividends in this calc; UCITS funds lose ~15% WHT on dividends (~0.1%/yr) and the TER. Daily Xetra closes are 17:30 CET vs US 16:00 ET,
so daily tracking error is large; only multi-year totals matter."""
import numpy as np, pandas as pd, yfinance as yf
T = ['SXRV.DE', 'EQQQ.DE', 'EXXT.DE', 'LYMS.DE', 'EQAC.DE', 'XNAS.DE', 'NQSE.DE']
px = yf.download(T + ['QQQ', 'EURUSD=X'], start='2017-01-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
ref = (px['QQQ'] / px['EURUSD=X'])
rows = []
for t in T:
    if t not in px.columns or px[t].dropna().empty: rows.append(dict(etf=t, note='no data')); continue
    for yrs in (5, 8):
        a = pd.Timestamp('2026-12-11') - pd.DateOffset(years=yrs)
        s = pd.concat([px[t], ref], axis=1).dropna().loc[a:]
        if len(s) < 200 * yrs or s.index[0] > a + pd.Timedelta(days=30): rows.append(dict(etf=t, years=yrs, note='too short')); continue
        n = (s.index[-1] - s.index[0]).days / 365.25
        e = (s.iloc[-1, 0] / s.iloc[0, 0]) ** (1 / n) - 1; q = (s.iloc[-1, 1] / s.iloc[0, 1]) ** (1 / n) - 1
        rows.append(dict(etf=t, years=yrs, etf_pct_yr=round(e * 100, 2), qqq_eur_pct_yr=round(q * 100, 2), gap_pct_yr=round((e - q) * 100, 2)))
print(pd.DataFrame(rows).to_markdown(index=False))
