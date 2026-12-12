"""VIX futures expiry cycle (12 Dec 2026, worker). Short-term VIX ETPs (VIXY long, SVXY short at -0.5x since 2018) roll daily from
front to second month; the front contract converges to spot VIX into expiry. Idea: VIXY loses most in the days right AFTER
expiry (new front month = steep part of the curve) or BEFORE it. Rule fixed in advance: VIX expiry = the Wednesday 30 days before
the 3rd Friday of the next month (holiday -> previous trading day). Buckets by trading days to the next expiry.
VIXY / SVXY daily close-to-close, 2012-18 / 2019-26. Pass = a bucket with same sign and |t| >= 2 in both periods for SVXY,
and a sleeve (SVXY only in that bucket) with Sharpe >= 0.8 in both after 0.03%/side."""
import numpy as np, pandas as pd, yfinance as yf
px = yf.download(['VIXY', 'SVXY', 'SPY'], start='2011-10-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
idx = px['SPY'].dropna().index
def third_fri(y, m):
    d = pd.Timestamp(y, m, 1); return d + pd.Timedelta(days=(4 - d.weekday()) % 7 + 14)
exp = []
for y in range(2011, 2028):
    for m in range(1, 13):
        n = pd.Timestamp(y, m, 1) + pd.DateOffset(months=1); e = third_fri(n.year, n.month) - pd.Timedelta(days=30)
        i = idx.searchsorted(e, side='right') - 1          # holiday -> previous trading day
        if 0 <= i < len(idx) and abs((idx[i] - e).days) < 5: exp.append(idx[i])
exp = pd.DatetimeIndex(sorted(set(exp)))
pos = pd.Series(np.arange(len(idx)), index=idx); ep = pos.reindex(exp).dropna().astype(int).values
to_next = pd.Series([ep[ep >= p].min() - p if (ep >= p).any() else np.nan for p in pos.values], index=idx)
since = pd.Series([p - ep[ep < p].max() if (ep < p).any() else np.nan for p in pos.values], index=idx)
lab = pd.Series('mid', index=idx)
lab[to_next.between(1, 5)] = 'last 5 days before expiry'
lab[to_next == 0] = 'expiry day'
lab[since.between(1, 5)] = 'first 5 days after expiry'
rows = []
for s in ['VIXY', 'SVXY']:
    r = px[s].pct_change().reindex(idx)
    for per, a, b in [('2012-18', '2012', '2018-01-31'), ('2019-26', '2019', '2026')]:   # Feb 2018: SVXY blow-up + leverage change
        x = r.loc[a:b].dropna(); L = lab.reindex(x.index)
        for g in ['first 5 days after expiry', 'mid', 'last 5 days before expiry', 'expiry day']:
            i, o = x[L == g], x[L != g]; se = np.sqrt(i.var() / len(i) + o.var() / len(o))
            rows.append(dict(sym=s, per=per, bucket=g, n=len(i), bp=round(i.mean() * 1e4, 1), rest_bp=round(o.mean() * 1e4, 1), diff_t=round((i.mean() - o.mean()) / se, 2)))
print(pd.DataFrame(rows).to_markdown(index=False))
