"""M6 (12 Dec 2026, worker): can the MRD signal pass a 50K futures eval? Evals must be flat by 15:55 ET, so only the
NEXT-DAY part is allowed: after an MRD signal on QQQ at the close (day t), buy MNQ at day t+1 open (9:30), sell at the close.
P&L = N x MNQ ($2/pt) with NQ ~ 41 x QQQ, fees $1.40/contract + 1 tick slippage per side. Rules (tools/eval_forward.py):
target +$3,000, max loss $2,000 trailing from the highest EOD balance, pass within 10 trading days, best day <= 50% of profit.
Start an attempt on every trading day 2010-2026; pass % vs a 'trade every day' baseline. Fit period caveat: MRD rule from 2016-26."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2
d = yf.download('QQQ', start='2008-01-01', end='2026-12-12', auto_adjust=False, progress=False)
o, h, l, c = (d[k].squeeze() for k in ('Open', 'High', 'Low', 'Close'))
ibs = (c - l) / (h - l).replace(0, np.nan)
sig = ((ibs < .3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).shift(1).fillna(False).astype(bool)   # signal from yesterday's close
pts = (c - o) * 41.0                                         # NQ points of the open->close move
low_pts = (l - o) * 41.0                                     # worst intraday excursion for a long
def attempt(i0, N, mask):
    bal, peak = 0.0, 0.0; best = 0.0; days = 0
    for i in range(i0, min(i0 + 10, len(pts))):
        days += 1
        if not mask.iloc[i]: continue
        cost = N * (1.40 + 2 * 0.25 * 2.0)
        if bal + N * 2.0 * low_pts.iloc[i] - cost <= peak - 2000: return 'fail'      # intraday breach
        pnl = N * 2.0 * pts.iloc[i] - cost; bal += pnl; best = max(best, pnl)
        if bal <= peak - 2000: return 'fail'
        peak = max(peak, min(bal, 0.0) if False else bal) if bal > peak else peak
        if bal >= 3000 and best <= 0.5 * bal: return 'pass'
    return 'timeout'
rows = []
idx = pts.index; starts = [i for i, t in enumerate(idx) if t.year >= 2010 and i + 10 < len(idx)]
for nm, mask in [('MRD next-day long', sig), ('long every day (baseline)', pd.Series(True, idx))]:
    for N in (3, 5, 8):
        res = pd.Series([attempt(i, N, mask) for i in starts], index=idx[starts])
        for per, a, b in [('2010-15','2010','2015'), ('2016-26','2016','2026')]:
            x = res.loc[a:b]
            rows.append(dict(rule=nm, mnq=N, period=per, attempts=len(x), pass_pct=round((x=='pass').mean()*100, 1),
                             fail_pct=round((x=='fail').mean()*100, 1), timeout_pct=round((x=='timeout').mean()*100, 1)))
print(pd.DataFrame(rows).to_markdown(index=False))
