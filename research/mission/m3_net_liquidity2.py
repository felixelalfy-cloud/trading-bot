"""Follow-up to m3_net_liquidity.md (12 Dec 2026, worker): is the 4-week net-liquidity signal just momentum, or one component?
OLS of next-week SPY return on [4w net-liq change, past 4w SPY return, past 1w SPY return]; components WALCL / TGA / RRP alone.
Also the pre-2009 era is not available for RRP/TGA weekly in the same form -> unseen check impossible; 2009-17 / 2018-26 only."""
import numpy as np, pandas as pd, yfinance as yf
rd = lambda s: pd.to_numeric(pd.read_csv(f'/tmp/claude-0/fred_{s}.csv', index_col=0, parse_dates=True).iloc[:, 0], errors='coerce')
w, t, r = rd('WALCL'), rd('WTREGEN'), rd('RRPONTSYD') * 1000
t = t.reindex(w.index, method='ffill'); r = r.reindex(w.index, method='ffill').fillna(0)
comp = pd.DataFrame({'netliq': w - t - r, 'walcl': w, 'minus_tga': -t, 'minus_rrp': -r}).dropna()
comp.index = comp.index + pd.Timedelta(days=2)
px = yf.download(['SPY'], start='2008-12-01', end='2026-12-12', auto_adjust=True, progress=False)['Close'].squeeze()
fri = px.resample('W-FRI').last().dropna()
f = fri.shift(-1) / fri - 1; p4 = fri / fri.shift(4) - 1; p1 = fri.pct_change()
C = comp.reindex(fri.index, method='ffill'); base = C['netliq'].abs()
rows = []
for k in ['netliq', 'walcl', 'minus_tga', 'minus_rrp']:
    s4 = C[k].diff(4) / base.shift(4)                                  # change in % of net liquidity (comparable scale)
    for per, a, b in [('2009-17', '2009', '2017'), ('2018-26', '2018', '2026')]:
        X = pd.DataFrame({'s': s4, 'p4': p4, 'p1': p1, 'f': f}).loc[a:b].dropna()
        Z = (X[['s', 'p4', 'p1']] - X[['s', 'p4', 'p1']].mean()) / X[['s', 'p4', 'p1']].std(); A = np.column_stack([np.ones(len(Z)), Z.values])
        beta, res, *_ = np.linalg.lstsq(A, X.f.values, rcond=None); e = X.f.values - A @ beta
        cov = np.linalg.inv(A.T @ A) * (e @ e) / (len(e) - A.shape[1]); tt = beta / np.sqrt(np.diag(cov))
        rows.append(dict(component=k, per=per, n=len(X), t_signal=round(tt[1], 2), t_past4w=round(tt[2], 2), t_past1w=round(tt[3], 2),
                         corr_signal_past4w=round(X.s.corr(X.p4), 2)))
print(pd.DataFrame(rows).to_markdown(index=False))
