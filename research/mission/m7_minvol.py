"""M7 (12 Dec 2026, worker): low-volatility factor ETFs as a buy & hold core for IBKR (UCITS twins exist, e.g. MSCI World/USA Min Vol).
SPLV, USMV vs SPY, QQQ, and 50/50 QQQ+USMV. Buy & hold, no costs (one order). Periods 2012-19 / 2020-26 (USMV starts Oct 2011)."""
import numpy as np, pandas as pd, yfinance as yf
from lib import stats
px = yf.download(['SPLV','USMV','SPY','QQQ'], start='2011-11-01', end='2026-12-12', auto_adjust=True, progress=False)['Close'].dropna()
R = px.pct_change()
R['50/50 QQQ+USMV (yearly rebal)'] = 0.5 * R.QQQ + 0.5 * R.USMV
rows = []
for c in R.columns:
    for per, a, b in [('2012-19','2012','2019'), ('2020-26','2020','2026')]:
        rows.append(dict(asset=c, period=per, **stats(R[c].loc[a:b])))
print(pd.DataFrame(rows).to_markdown(index=False))
