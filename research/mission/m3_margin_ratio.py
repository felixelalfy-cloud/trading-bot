"""FINRA leverage ratio = margin debit / (free credits in cash + margin accounts) (17 Dec 2026, run H). High = investors levered.
Next 3-month SPY/QQQ return (non-overlapping quarters) regressed on the ratio's z vs its trailing 60 months (1-month publication lag).
Halves 2003-14 / 2015-26 (free credits start ~2000?). Pass = t <= -2 (or >= 2) same sign both halves."""
import os, numpy as np, pandas as pd, yfinance as yf, statsmodels.api as sm
HERE = os.path.dirname(os.path.abspath(__file__))
m = pd.read_excel(os.path.join(HERE, 'finra_margin.xlsx')); m.index = pd.PeriodIndex(m['Year-Month'].astype(str), freq='M'); m = m.sort_index()
ratio = (m.iloc[:, 1] / (m.iloc[:, 2] + m.iloc[:, 3])).astype(float).shift(1)
z = (ratio - ratio.rolling(60, min_periods=36).mean()) / ratio.rolling(60, min_periods=36).std()
px = yf.download(['SPY', 'QQQ'], start='1999-01-01', auto_adjust=True, progress=False)['Close'].resample('ME').last(); px.index = px.index.to_period('M')
out = ['# FINRA leverage ratio -> next 3 months (17 Dec 2026, run H)\n', f'ratio data {ratio.dropna().index.min()}..{ratio.index.max()}\n', '| sym | half | n | b (3m ret per 1 z) % | t |', '|---|---|---|---|---|']
for s in ['SPY', 'QQQ']:
    f3 = px[s].shift(-3) / px[s] - 1
    for lo, hi in [('2003', '2014'), ('2015', '2026')]:
        D = pd.DataFrame({'f': f3, 'z': z}).loc[lo:hi].dropna().iloc[::3]
        r = sm.OLS(D.f, sm.add_constant(D.z)).fit()
        out.append(f'| {s} | {lo}-{hi} | {len(D)} | {r.params["z"]*100:+.2f} | {r.tvalues["z"]:+.2f} |')
out.append(f'\nNow: ratio z {z.dropna().iloc[-1]:+.2f}')
open(os.path.join(HERE, 'm3_margin_ratio.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
