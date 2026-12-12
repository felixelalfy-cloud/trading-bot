"""Engine core (MRD 1x + 0.5 ROT + 0.5 tme + 0.5 auct short; no PEAD) by macro regime 2006-2026 (12 Dec 2026, worker).
TLT stands in for VGLT/SPTL (corr 0.98), GLD for IAU. Costs 0.03%/side. Gives the M4 yardstick for today's regime
(CPI > 3%, Fed balance sheet flat) next to the all-period numbers. Expectation only."""
import numpy as np, pandas as pd, yfinance as yf
rd = lambda p: pd.to_numeric(pd.read_csv(p, index_col=0, parse_dates=True).iloc[:, 0], errors='coerce').dropna()
P = yf.download(['QQQ', 'SMH', 'XLK', 'TLT', 'GLD'], start='2004-06-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L = P['Close'].dropna(), P['High'].dropna(), P['Low'].dropna(); idx = C.index; R = C.pct_change()
def rsi2(c):
    d = c.diff(); up = d.clip(lower=0).ewm(alpha=0.5).mean(); dn = (-d.clip(upper=0)).ewm(alpha=0.5).mean(); return 100 - 100 / (1 + up / dn)
W = pd.DataFrame(0.0, index=idx, columns=['QQQ', 'SMH', 'XLK', 'TLT', 'GLD', 'TLTme', 'TLTau'])
for s in ['QQQ', 'SMH', 'XLK']:
    W[s] = ((((C[s] - L[s]) / (H[s] - L[s])) < 0.3) | ((rsi2(C[s]) < 20) & (C[s] > C[s].rolling(200).mean()))).astype(float) / 3
mom = C[['TLT', 'GLD']] / C[['TLT', 'GLD']].shift(126) - 1
me = pd.Series(idx, index=idx).groupby(idx.to_period('M')).transform('max') == idx; cur = {'TLT': 0.0, 'GLD': 0.0}; rows = []
for d in idx:
    if me[d]:
        m = mom.loc[d].dropna(); m = m[m > 0]; cur = {'TLT': 0.0, 'GLD': 0.0}
        if len(m): cur[m.idxmax()] = 0.5
    rows.append(dict(cur))
W[['TLT', 'GLD']] = pd.DataFrame(rows, index=idx).values
ym = idx.to_period('M'); rank = pd.Series(1, index=idx).groupby(ym).cumsum(); cnt = pd.Series(1, index=idx).groupby(ym).transform('sum')
W['TLTme'] = ((cnt - rank) == 3).astype(float) * 0 + 0.0
hold_me = ((cnt - rank) < 3)                                    # return days = last 3 -> weight set at the close before
W['TLTme'] = hold_me.shift(-1).fillna(False).astype(float) * 0.5
A = pd.to_datetime(pd.read_csv('auction_dates_30y.csv').date); au = pd.Series(0.0, index=idx)
for a in A:
    i = idx.searchsorted(a)
    if i < len(idx) and idx[i] == a and i >= 5: au.iloc[i - 5:i] = -0.5     # short from close of day -5 to close of day 0
W['TLTau'] = au
Rx = R.copy(); Rx['TLTme'] = R['TLT']; Rx['TLTau'] = R['TLT']
r = (W.shift(1) * Rx[W.columns]).sum(axis=1) - W.diff().abs().sum(axis=1) * 0.0003
r = r.loc['2006':]
cpi = rd('/tmp/claude-0/fred_CPIAUCSL.csv').pct_change(12); cpi.index = cpi.index + pd.DateOffset(months=2); inf = cpi.reindex(r.index, method='ffill')
w = rd('/tmp/claude-0/fred_WALCL.csv'); w.index += pd.Timedelta(days=1); bs = (w / w.shift(13) - 1).reindex(r.index, method='ffill')
out = []
for nm, m in [('all 2006-26', pd.Series(True, index=r.index)), ('CPI > 3%', inf > 0.03), ('Fed BS flat', bs.abs() <= 0.01),
              ('CPI > 3% AND BS flat (today)', (inf > 0.03) & (bs.abs() <= 0.01)), ('CPI <= 3%', inf <= 0.03)]:
    x = r[m.fillna(False)]; mo = (1 + x).groupby(x.index.to_period('M')).prod() - 1
    out.append(dict(regime=nm, days=len(x), ret_pct_yr=round(x.mean() * 252 * 100, 1), sharpe=round(x.mean() / x.std() * np.sqrt(252), 2),
                    month_p10_pct=round(mo.quantile(0.1) * 100, 1), month_median_pct=round(mo.median() * 100, 1), month_p90_pct=round(mo.quantile(0.9) * 100, 1)))
print(pd.DataFrame(out).to_markdown(index=False))
tm = ((inf > 0.03) & (bs.abs() <= 0.01)).fillna(False)
x = r[tm]; print('\nToday-regime days by year:', x.groupby(x.index.year).size().to_dict())
print('Today-regime return by year (%):', ((1 + x).groupby(x.index.year).prod().sub(1).mul(100).round(1)).to_dict())
# per sleeve in today's regime vs all
print('\nPer sleeve (annualized % of the account / Sharpe):')
sl = {'MRD': ['QQQ', 'SMH', 'XLK'], 'ROT 0.5': ['TLT', 'GLD'], 'tme 0.5': ['TLTme'], 'auct 0.5': ['TLTau']}
rows = []
for k, cols in sl.items():
    x = ((W[cols].shift(1) * Rx[cols]).sum(axis=1) - W[cols].diff().abs().sum(axis=1) * 0.0003).loc['2006':]
    for nm, m in [('all', pd.Series(True, index=x.index)), ('today regime', tm.reindex(x.index).fillna(False))]:
        y = x[m]; rows.append(dict(sleeve=k, sample=nm, ret_pct_yr=round(y.mean() * 252 * 100, 1), sharpe=round(y.mean() / y.std() * np.sqrt(252), 2) if y.std() > 0 else np.nan))
print(pd.DataFrame(rows).to_markdown(index=False))
