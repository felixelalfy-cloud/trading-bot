"""12 Dec 2026 pm (worker): dividend-month premium (Hartzmark & Solomon 2013): stocks PREDICTED to go ex-dividend this month
(they did 12 months ago, i.e. same calendar month last year) beat other dividend payers. Universe: the 346 PEAD names that pay
dividends (293). Long the predicted payers each month, equal weight, vs all payers equal weight (long-short spread and long-only
excess). Prices: total-return closes (yfinance adjusted, /tmp/claude-0/pead_oc.pkl). Cost 0.05%/side on the monthly turnover.
Pass = spread t >= 2 in 2 of 3 periods and positive in all."""
import numpy as np, pandas as pd
from lib import stats
C = pd.read_pickle('/tmp/claude-0/pead_oc.pkl')['Close']; D = pd.read_pickle('/tmp/claude-0/divs.pkl')
M = C.resample('ME').last(); MR = M.pct_change()
names = [s for s in D if s in M.columns]
ex = pd.DataFrame(False, index=M.index, columns=names)
for s in names:
    d = D[s].index.tz_localize(None) if D[s].index.tz is not None else D[s].index
    mm = pd.Series(1, index=d).resample('ME').sum().reindex(M.index).fillna(0) > 0
    ex[s] = mm
pred = ex.shift(12).fillna(False).astype(bool)          # paid in the same month last year
payer = ex.rolling(24, min_periods=12).sum().shift(1) > 0   # any dividend in the last 24 months (known)
rows = []; L = []; A = []
for d in M.index[13:]:
    p = pred.loc[d] & payer.loc[d]; a = payer.loc[d]
    r = MR.loc[d, names]
    L.append(r[p].mean() if p.sum() >= 10 else np.nan); A.append(r[a].mean() if a.sum() >= 10 else np.nan)
L = pd.Series(L, index=M.index[13:]); A = pd.Series(A, index=M.index[13:])
spread = (L - A - 0.001).dropna()      # ~2/3 turnover per month in and out -> ~0.1% cost
out = []
for per, a, b in [('2005-12', '2005', '2012'), ('2013-19', '2013', '2019'), ('2020-26', '2020', '2026')]:
    x = spread.loc[a:b]
    out.append(dict(period=per, months=len(x), spread_pct_mo=round(x.mean() * 100, 3), t=round(x.mean() / x.std() * np.sqrt(len(x)), 2),
                    win=round((x > 0).mean() * 100)))
md = ["# Dividend-month premium on 293 large-cap payers (12 Dec 2026 pm, worker)", "",
      "Spread = predicted ex-div names minus all payers, per month, after ~0.1% cost. Adjusted closes (dividend included).", "",
      pd.DataFrame(out).to_markdown(index=False)]
open('m3_div_month.md', 'w').write("\n".join(md)); print("\n".join(md))
