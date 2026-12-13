"""Time-series factor momentum (Ehsani-Linnainmaa 2019; Gupta-Kelly 2019) - 13 Dec 2026, worker.
Ken French daily factors (SMB HML RMW CMA MOM; data to Oct 2026, fetched from mba.tuck.dartmouth.edu).
Rule: each month hold each factor (equal weight) only if its prior 12-month return > 0, else 0. Compare to always-on.
Pre-registered periods: 1975-2004 / 2005-15 / 2016-26 (published 2019 -> 2020-26 is post-publication).
Then: tradable ETF version 2014-26: 'factor ETFs' MTUM/QUAL/USMV/VLUE/IJR minus SPY (long-only tilt, 12m rule)."""
import io, numpy as np, pandas as pd, yfinance as yf
def rd(f, skip):
    t = open(f).read().split('\n'); s = [i for i, l in enumerate(t) if l.startswith(',')][0]
    lines = [t[s]] + [l for l in t[s + 1:] if l[:1].isdigit()]
    d = pd.read_csv(io.StringIO('\n'.join(lines)), index_col=0); d.index = pd.to_datetime(d.index.astype(str), format='%Y%m%d'); return d / 100
F = rd('/tmp/claude-0/F-F_Research_Data_5_Factors_2x3_daily.csv', 0)[['SMB','HML','RMW','CMA']].join(rd('/tmp/claude-0/F-F_Momentum_Factor_daily.csv', 0).rename(columns=lambda c: 'MOM'))
M = (1 + F).resample('ME').prod() - 1
sig = (((1 + M).rolling(12).apply(np.prod, raw=True) - 1) > 0).shift(1)
on = M.where(sig.astype(bool)).fillna(0).mean(axis=1); allf = M.mean(axis=1)
def st(x):
    x = x.dropna(); return dict(ret_yr=round(x.mean() * 1200, 2), sharpe=round(x.mean() / x.std() * 12 ** .5, 2), t=round(x.mean() / x.std() * len(x) ** .5, 2))
rows = []
for per, a, b in [('1975-2004', '1975', '2004'), ('2005-15', '2005', '2015'), ('2016-26', '2016', '2026'), ('2020-26', '2020', '2026')]:
    d = (on - allf).loc[a:b]
    rows.append(dict(rule='TS factor mom (12m>0)', period=per, **st(on.loc[a:b]), diff_vs_always=round(d.mean() * 1200, 2), diff_t=round(d.mean() / d.std() * len(d) ** .5, 2)))
    rows.append(dict(rule='always-on 5 factors', period=per, **st(allf.loc[a:b])))
o1 = pd.DataFrame(rows).to_markdown(index=False); print(o1)
# ETF version
E = ['MTUM', 'QUAL', 'USMV', 'VLUE', 'IJR', 'SPY']
px = yf.download(E, start='2013-06-01', end='2026-12-12', auto_adjust=True, progress=False)['Close'].resample('ME').last()
R = px.pct_change(fill_method=None); X = R[E[:-1]].sub(R['SPY'], axis=0)
s2 = (((1 + X).rolling(12).apply(np.prod, raw=True) - 1) > 0).shift(1)
tilt = X.where(s2.astype(bool)).fillna(0).mean(axis=1) - 0.0012 * s2.astype(float).diff().abs().mean(axis=1).fillna(0)
rows2 = []
for per, a, b in [('2014-19', '2014', '2019'), ('2020-26', '2020', '2026')]:
    rows2.append(dict(rule='ETF tilt vs SPY (12m>0)', period=per, **st(tilt.loc[a:b])))
    rows2.append(dict(rule='ETF all-on vs SPY', period=per, **st(X.mean(axis=1).loc[a:b])))
o2 = pd.DataFrame(rows2).to_markdown(index=False); print(o2)
open('m3_factor_mom.md', 'w').write('# Time-series factor momentum (13 Dec 2026)\n\n' + __doc__ + '\n\n' + o1 + '\n\n' + o2 + '\n')
