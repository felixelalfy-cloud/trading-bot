"""17 Dec 2026 (worker, run N): aggregate closed-end fund discount as a SENTIMENT signal (Lee-Shleifer-Thaler 1991), new data from
m3_cef_discount.py. Index S = cross-sectional median of each fund's discount minus its own 252d mean (equity + all CEFs), known
at t-1. Pre-registered tests: (1) next-21-day SPY / QQQ excess return by S tercile (thresholds from the trailing 3 years only);
(2) predictive regression of next-month QQQ return on month-end S (Newey-West-ish via non-overlapping months);
(3) MRD booster: next-day QQQ return on MRD-type dip days (RSI2<20 or IBS<0.3, close>SMA200) split by S < 0 vs >= 0.
Periods 2006-15 / 2016-26."""
import warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore')
import m3_cef_discount as M
from lib import rsi2
raw, D = M.raw, M.D
dev = D - D.rolling(252, min_periods=200).mean()
S = dev.median(axis=1).shift(1)
Cq = raw['Adj Close']['QQQ']; Cs = raw['Adj Close']['SPY']
H, L, Cr = raw['High']['QQQ'], raw['Low']['QQQ'], raw['Close']['QQQ']
out = []
for name, C in [('SPY', Cs), ('QQQ', Cq)]:
    fwd = C.shift(-21) / C - 1
    for per, a, b in [('2006-15', '2006', '2015'), ('2016-26', '2016', '2026')]:
        s = S.loc[a:b]; f = fwd.loc[a:b]
        lo = S.rolling(756, min_periods=500).quantile(1 / 3).loc[a:b]; hi = S.rolling(756, min_periods=500).quantile(2 / 3).loc[a:b]
        g = np.where(s <= lo, 'wide (fear)', np.where(s >= hi, 'narrow (greed)', 'mid'))
        t = pd.DataFrame(dict(f=f, g=g)).dropna()
        m = t.groupby('g').f.agg(['mean', 'count'])
        # monthly non-overlapping regression
        me = s.groupby(s.index.to_period('M')).last(); fm = C.loc[a:b].groupby(C.loc[a:b].index.to_period('M')).last().pct_change().shift(-1)
        j = pd.concat([me, fm], axis=1).dropna(); x, y = j.iloc[:, 0], j.iloc[:, 1]
        bb = np.polyfit(x, y, 1)[0]; e = y - np.polyval(np.polyfit(x, y, 1), x); se = np.sqrt(e.var() / ((x - x.mean()) ** 2).sum())
        out.append(dict(asset=name, period=per, fear_21d=round(m.loc['wide (fear)', 'mean'] * 100, 2) if 'wide (fear)' in m.index else None,
                        mid_21d=round(m.loc['mid', 'mean'] * 100, 2), greed_21d=round(m.loc['narrow (greed)', 'mean'] * 100, 2) if 'narrow (greed)' in m.index else None,
                        n_fear=int(m.loc['wide (fear)', 'count']) if 'wide (fear)' in m.index else 0, slope=round(bb, 3), slope_t=round(bb / se, 2)))
T = pd.DataFrame(out); print(T.to_string())
# MRD booster
ibs = (Cr - L) / (H - L); r2 = rsi2(Cr); sma = Cr.rolling(200).mean()
dip = ((r2 < 20) | (ibs < 0.3)) & (Cr > sma)
nxt = Cq.pct_change().shift(-1)
rows = []
for per, a, b in [('2006-15', '2006', '2015'), ('2016-26', '2016', '2026')]:
    d = dip.loc[a:b]; s = S.loc[a:b]; n = nxt.loc[a:b]
    for lab, m in [('S<0 (discounts wider than usual)', s < 0), ('S>=0', s >= 0)]:
        x = n[d & m].dropna(); rows.append(dict(period=per, split=lab, n=len(x), next_bp=round(x.mean() * 1e4, 1), t=round(x.mean() / x.std() * len(x) ** .5, 2)))
B = pd.DataFrame(rows); print(B.to_string())
open('m3_cef_sentiment.md', 'w').write('# Aggregate CEF discount as sentiment signal (17 Dec 2026, run N)\n\n' + __doc__ + '\n\n## Forward 21d returns by S tercile + monthly slope\n\n'
    + T.to_markdown(index=False) + '\n\n## MRD-type dip days split by S\n\n' + B.to_markdown(index=False) + '\n')
