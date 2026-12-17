"""Cboe option-strategy benchmark indices vs buy & hold (17 Dec 2026, run I).
Question: is a covered-call / put-write product (UCITS versions exist: e.g. JEPQ/QYLD-style income ETFs) a better real-money
holding for Felix's ~1k EUR IBKR account than plain Nasdaq/S&P or option D? Data: cdn.cboe.com daily_prices/<IDX>_History.csv
(PUT, BXM, BXMD, BXN = Nasdaq-100 buy-write, CNDR, PPUT, WPUT, CLL), month-end values. Benchmarks: S&P 500 TR (^SP500TR), QQQ (adj).
Monthly returns, periods 1991-2006 / 2007-16 / 2017-26. Pass for IBKR: Sharpe >= benchmark + 0.1 in all periods and alpha t >= 2 unseen."""
import os, numpy as np, pandas as pd, yfinance as yf
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data_cboe_strat')
idx = {}
for f in sorted(os.listdir(D)):
    s = pd.read_csv(os.path.join(D, f)); s.columns = ['date', 'v']
    s['date'] = pd.to_datetime(s['date'], format='%m/%d/%Y', errors='coerce'); s = s.dropna().set_index('date')['v']
    idx[f[:-4]] = s[s > 0].resample('ME').last()
bm = yf.download(['^SP500TR', 'QQQ'], start='1988-01-01', end='2026-12-17', auto_adjust=True, progress=False)['Close'].resample('ME').last()
idx['SPXTR'] = bm['^SP500TR']; idx['QQQ'] = bm['QQQ']
M = pd.DataFrame(idx).pct_change(fill_method=None)
M = M[M.index <= '2026-11-30']
def st(r, b):
    r = r.dropna(); b = b.reindex(r.index)
    if len(r) < 36: return None
    eq = (1 + r).cumprod(); sh = r.mean() / r.std() * 12 ** .5
    X = np.column_stack([np.ones(len(b)), b.values]); y = r.values
    beta = np.linalg.lstsq(X, y, rcond=None)[0]; e = y - X @ beta
    se = np.sqrt(e @ e / (len(y) - 2) * np.linalg.inv(X.T @ X).diagonal())
    return dict(n=len(r), cagr=round((eq.iloc[-1] ** (12 / len(r)) - 1) * 100, 1), vol=round(r.std() * 12 ** .5 * 100, 1), sharpe=round(sh, 2),
                maxdd=round((eq / eq.cummax() - 1).min() * 100, 1), beta=round(beta[1], 2), alpha_yr=round(beta[0] * 1200, 1), alpha_t=round(beta[0] / se[0], 2))
rows = []
for per, a, b in [('1991-2006', '1991', '2006'), ('2007-16', '2007', '2016'), ('2017-26', '2017', '2026')]:
    for k in ['SPXTR', 'PUT', 'BXM', 'BXMD', 'CNDR', 'PPUT', 'WPUT', 'CLL', 'QQQ', 'BXN']:
        bench = 'QQQ' if k in ('BXN',) else 'SPXTR'
        s = st(M[k].loc[a:b], M[bench].loc[a:b])
        if s: rows.append(dict(idx=k, period=per, bench=bench, **s))
T = pd.DataFrame(rows); o = T.to_markdown(index=False); print(o)
# 2022 and 2020 stress
yr = M.loc['2000':'2026'].groupby(M.loc['2000':'2026'].index.year).apply(lambda x: (1 + x).prod() - 1) * 100
yt = yr[['SPXTR', 'PUT', 'BXM', 'BXMD', 'CLL', 'QQQ', 'BXN']].round(1); print(yt.to_markdown())
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'm7_cboe_optstrat.md'), 'w').write(
    '# Cboe option-strategy indices vs buy & hold (17 Dec 2026, run I)\n\n' + __doc__ + '\n\nNote: index values are before ETF fees (~0.35-0.6%/yr for income ETFs) and before IBKR costs.\n\n' + o + '\n\n## Calendar years (%)\n\n' + yt.to_markdown() + '\n')
