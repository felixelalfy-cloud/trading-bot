"""Popular retail rule (12 Dec 2026, worker): 3x Nasdaq (TQQQ) only while QQQ > SMA200, else cash. Synthetic 3x daily QQQ
(minus 0.95%/yr TER and 2x short-rate financing via ^IRX) so 2000-04 can be tested. Decide at close, 0.05%/side.
Compare QQQ buy & hold, synthetic 3x buy & hold, and 1x QQQ>SMA200. Periods 2000-04 / 2005-15 / 2016-26."""
import numpy as np, pandas as pd, yfinance as yf
from lib import stats
px = yf.download(['QQQ', '^IRX'], start='1999-03-01', end='2026-12-12', auto_adjust=True, progress=False)['Close'].ffill().dropna()
r = px['QQQ'].pct_change(); rf = px['^IRX'] / 100 / 252
r3 = 3 * r - 2 * rf - 0.0095 / 252
on = (px['QQQ'] > px['QQQ'].rolling(200).mean()).astype(float).shift(1).fillna(0)
tc = on.diff().abs().fillna(0) * 0.0005
rows = []
for nm, x in [('QQQ buy & hold', r), ('3x buy & hold', r3), ('1x when QQQ>SMA200', on * r + (1 - on) * rf - tc), ('3x when QQQ>SMA200', on * r3 + (1 - on) * rf - tc)]:
    for per, a, b in [('2000-04','2000','2004'), ('2005-15','2005','2015'), ('2016-26','2016','2026')]:
        rows.append(dict(rule=nm, period=per, **stats(x.loc[a:b])))
print(pd.DataFrame(rows).to_markdown(index=False))
