"""Extra unseen period (12 Dec 2026, worker): MRD live rule in the dot-com crash 2000-2004 (never tested; ETFs exist since 1998-2000).
1/3 per ETF where data exists (QQQ 1999, XLK 1998, SMH 2000-06), 0.03% and 0.06%/side. Also ROT (TLT from 2002-07 only -> IEF/GLD not
available either, so MRD alone). Compare QQQ buy & hold."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats
px = yf.download(['QQQ','SMH','XLK'], start='1998-01-01', end='2005-12-31', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']
rows = []
for cost in (0.0003, 0.0006):
    legs = []
    for s in ['QQQ','SMH','XLK']:
        c = C[s].dropna(); h, l = H[s].reindex(c.index), L[s].reindex(c.index)
        ibs = (c - l) / (h - l).replace(0, np.nan)
        on = ((ibs < .3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float)
        legs.append((on.shift(1) * c.pct_change() - on.diff().abs().shift(1).fillna(0) * cost).rename(s))
    df = pd.concat(legs, axis=1)
    x = df.mean(axis=1, skipna=True)   # average of legs that exist
    for per, a, b in [('2000-02 crash','2000','2002'), ('2003-04','2003','2004'), ('2000-04','2000','2004')]:
        rows.append(dict(name=f'MRD cost {cost*100:.2f}%', period=per, **stats(x.loc[a:b])))
q = C['QQQ'].pct_change()
for per, a, b in [('2000-02 crash','2000','2002'), ('2003-04','2003','2004'), ('2000-04','2000','2004')]:
    rows.append(dict(name='QQQ buy & hold', period=per, **stats(q.loc[a:b])))
print(pd.DataFrame(rows).to_markdown(index=False))
x = x.loc['2000':'2004']; print('\nper year % (0.06%):'); print((x.groupby(x.index.year).apply(lambda z: (1+z).prod()-1)*100).round(1).to_frame().T.to_markdown())
