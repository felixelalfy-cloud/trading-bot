"""FINRA margin debt as a risk-off signal (17 Dec 2026, run H; NEW data: finra.org margin-statistics.xlsx, monthly 1997-2026).
Publication lag: month m is published ~3rd week of m+1 -> usable at the end of m+1 (we lag by 1 full month).
Rules fixed in advance:
 R1 trend: hold the index next month if margin debt (lagged) > its 12-month average, else cash (0%).
 R2 froth: hold unless margin debt yoy growth (lagged) is in the top 20% of its trailing 10y history.
 Also: next-month index return regression on lagged yoy growth.
SPY 1998-2011 / 2012-2026, QQQ 2000-2011 / 2012-2026. Cost 0.03%/side. Pass = Sharpe above buy & hold in both halves
with smaller max DD, or regression t <= -2 both halves (then a sizing input for option D)."""
import os, numpy as np, pandas as pd, yfinance as yf
HERE = os.path.dirname(os.path.abspath(__file__))
m = pd.read_excel(os.path.join(HERE, 'finra_margin.xlsx'))
m.index = pd.PeriodIndex(m['Year-Month'].astype(str), freq='M'); debt = m.iloc[:, 1].astype(float).sort_index()
lag = debt.shift(1)                                       # value known at the end of month t
yoy = lag / lag.shift(12) - 1
r1 = (lag > lag.rolling(12).mean()).astype(float)
pct = yoy.rolling(120, min_periods=60).apply(lambda x: (x[-1] >= np.nanpercentile(x, 80)), raw=True)
r2 = (pct < 0.5).astype(float).where(pct.notna(), 1.0)
px = yf.download(['SPY', 'QQQ'], start='1997-01-01', auto_adjust=True, progress=False)['Close']
mr = px.resample('ME').last().pct_change(); mr.index = mr.index.to_period('M')
def st(r):
    eq = (1 + r).cumprod(); return r.mean() / r.std() * np.sqrt(12), eq.iloc[-1] ** (12 / len(r)) - 1, (eq / eq.cummax() - 1).min()
out = ['# FINRA margin debt as a risk-off signal (17 Dec 2026, run H)\n', 'Monthly. Signal known at month end t (data lagged 1 month), applied to month t+1. Sharpe / CAGR / maxDD.\n',
       '| index | half | B&H | R1 trend | R2 froth | in-market R1/R2 % | regr t (yoy -> next month) |', '|---|---|---|---|---|---|---|']
import statsmodels.api as sm
for sym, halves in [('SPY', [('1998', '2011'), ('2012', '2026')]), ('QQQ', [('2000', '2011'), ('2012', '2026')])]:
    for lo, hi in halves:
        rr = mr[sym].loc[lo:hi].dropna()
        p1 = r1.shift(0).reindex(rr.index.shift(-1)).values; p2 = r2.reindex(rr.index.shift(-1)).values   # signal at end of previous month
        p1 = pd.Series(p1, index=rr.index).fillna(1); p2 = pd.Series(p2, index=rr.index).fillna(1)
        s1 = p1 * rr - p1.diff().abs().fillna(0) * 0.0003; s2 = p2 * rr - p2.diff().abs().fillna(0) * 0.0003
        y = pd.Series(yoy.reindex(rr.index.shift(-1)).values, index=rr.index)
        D = pd.DataFrame({'r': rr, 'y': y}).dropna(); reg = sm.OLS(D.r, sm.add_constant(D.y)).fit(cov_type='HAC', cov_kwds={'maxlags': 3})
        f = lambda s: '{:.2f} / {:.1f}% / {:.0f}%'.format(*[a * (100 if i else 1) for i, a in enumerate(st(s))])
        out.append(f'| {sym} | {lo}-{hi} | {f(rr)} | {f(s1)} | {f(s2)} | {p1.mean()*100:.0f}/{p2.mean()*100:.0f} | {reg.tvalues["y"]:+.2f} |')
out.append(f'\nNow (data to {debt.index[-1]}): margin debt {debt.iloc[-1]/1e3:,.0f} bn USD, yoy {debt.iloc[-1]/debt.iloc[-13]-1:+.1%}, R1 {"IN" if debt.iloc[-1] > debt.iloc[-12:].mean() else "OUT"}')
open(os.path.join(HERE, 'm3_margin_debt.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
