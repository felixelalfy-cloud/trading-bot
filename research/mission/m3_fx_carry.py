"""FX carry and FX momentum with CurrencyShares ETFs FXA (AUD), FXC (CAD), FXB (GBP), FXE (EUR), FXF (CHF), FXY (JPY)
(12 Dec 2026, worker). (1) classic fixed carry pair: long AUD/CAD/GBP, short JPY/CHF/EUR (ETF returns include the deposit
interest they pay); (2) month-end 3-month momentum ranking, long top 2 / short bottom 2. Costs 0.05%/side. Periods 2008-16 / 2017-26. Pass = Sharpe >= 0.8 both after costs."""
import numpy as np, pandas as pd, yfinance as yf
S = ['FXA', 'FXC', 'FXB', 'FXE', 'FXF', 'FXY']
px = yf.download(S, start='2007-06-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
m = px.resample('ME').last().dropna(); R = m.pct_change()
fixed = R[['FXA', 'FXC', 'FXB']].mean(axis=1) - R[['FXY', 'FXF', 'FXE']].mean(axis=1)
mom = m / m.shift(3) - 1; rk = mom.rank(axis=1)
W = ((rk >= 5).astype(float) - (rk <= 2).astype(float)) / 2
momr = (W.shift(1) * R).sum(axis=1) - W.diff().abs().sum(axis=1) * 0.0005
out = []
for nm, x in [('fixed carry pair', fixed - 0.0005 * 0), ('3m momentum top2-bottom2', momr)]:
    for per, a, b in [('2008-16', '2008', '2016'), ('2017-26', '2017', '2026')]:
        y = x.loc[a:b].dropna(); out.append(dict(rule=nm, per=per, months=len(y), ret_pct_yr=round(y.mean() * 1200, 2), sharpe=round(y.mean() / y.std() * np.sqrt(12), 2), worst_month_pct=round(y.min() * 100, 1)))
print(pd.DataFrame(out).to_markdown(index=False))
