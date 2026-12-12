"""M7 (12 Dec 2026, worker): for Felix (EUR), Nasdaq unhedged vs EUR-hedged. Unhedged = QQQ in EUR (EURUSD=X).
Hedged proxy = QQQ USD return minus the USD-EUR short-rate gap (3m T-bill ^IRX minus an approximate EUR 3m rate path), minus 0.2%/yr extra TER.
EUR rate path (approx., yearly avg %): from public ECB/Euribor history, coarse. Periods 2005-15 / 2016-26."""
import numpy as np, pandas as pd, yfinance as yf
from lib import stats
px = yf.download(['QQQ','EURUSD=X','^IRX'], start='2004-01-01', end='2026-12-12', auto_adjust=True, progress=False)['Close'].ffill().dropna()
eur3m = {2004:2.1,2005:2.2,2006:3.1,2007:4.3,2008:4.6,2009:1.2,2010:0.8,2011:1.4,2012:0.6,2013:0.2,2014:0.2,2015:0.0,2016:-0.3,2017:-0.3,
         2018:-0.3,2019:-0.4,2020:-0.4,2021:-0.5,2022:0.3,2023:3.4,2024:3.6,2025:2.1,2026:2.0}
r_usd = px['QQQ'].pct_change()
r_unh = (px['QQQ'] / px['EURUSD=X']).pct_change()
gap = (px['^IRX'] / 100 - pd.Series(px.index.year, index=px.index).map(eur3m) / 100) / 252
r_hed = r_usd - gap - 0.002 / 252
rows = []
for nm, x in [('Nasdaq unhedged (EUR)', r_unh), ('Nasdaq EUR-hedged (proxy)', r_hed), ('Nasdaq in USD', r_usd)]:
    for per, a, b in [('2005-15','2005','2015'), ('2016-26','2016','2026')]:
        rows.append(dict(version=nm, period=per, **stats(x.loc[a:b]), vol=round(x.loc[a:b].std()*np.sqrt(252)*100, 1)))
print(pd.DataFrame(rows).to_markdown(index=False))
print(f"\ncorr QQQ(USD) vs EURUSD daily: {pd.concat([r_usd, px['EURUSD=X'].pct_change()], axis=1).corr().iloc[0,1]:.2f}")
