"""12 Dec 2026 (worker): credit-spread regime switch. Moody's Baa minus 10y Treasury (FRED BAA10Y, daily since 1986).
Fixed in advance: signal known with 1 day lag; hold stocks (SPY; QQQ from 1999) when spread <= its 126-day mean, else
long Treasuries (VUSTX). (a) daily switching, cost 0.03%/side; (b) month-end switching only, cost 0.14%/order (IBKR 1k).
Compare with stocks buy & hold. Periods 1993-2005 / 2006-15 / 2016-26."""
import pandas as pd, numpy as np, yfinance as yf
from lib import stats, alpha
S = pd.read_csv('baa10y_fred.csv', index_col=0, parse_dates=True).iloc[:, 0].apply(pd.to_numeric, errors='coerce')
px = yf.download(['SPY', 'QQQ', 'VUSTX'], start='1992-06-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']; r = px.pct_change()
s = S.reindex(r.index).ffill()
on_daily = (s <= s.rolling(126).mean()).shift(2)          # spread known the next day -> trade at that close -> held the day after
me = r.index.to_series().groupby(r.index.to_period('M')).transform('max') == r.index.to_series()
on_m = (s <= s.rolling(126).mean()).where(me).ffill().shift(1)
rows = []
for eq in ['SPY', 'QQQ']:
    for nm, on, c in [('daily', on_daily, 0.0003), ('monthly', on_m, 0.0014)]:
        on_ = on.astype(float)
        strat = on_ * r[eq] + (1 - on_) * r['VUSTX'] - on_.diff().abs() * 2 * c
        for per, a, b in [('1993-2005', '1993', '2005'), ('2006-15', '2006', '2015'), ('2016-26', '2016', '2026')]:
            x = strat.loc[a:b].dropna(); q = r[eq].loc[x.index]
            if len(x) < 500: continue
            rows.append(dict(eq=eq, switch=nm, period=per, **stats(x), bh_sharpe=stats(q)['sharpe'], bh_dd=stats(q)['maxdd'], **alpha(x, q),
                             switches_yr=round(on_.loc[a:b].diff().abs().sum() / (len(x) / 252), 1)))
D = pd.DataFrame(rows); print(D.to_string())
open('m3_credit_regime.md', 'w').write('# Credit-spread regime switch stocks/Treasuries (12 Dec 2026)\n\n' + D.to_markdown(index=False) + '\n')
