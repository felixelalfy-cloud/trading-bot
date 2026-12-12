"""12 Dec 2026 (worker, M7): tme alone on the 10-Year Yield future, 1 contract, per year 1986-2026 (10y yields, FRED DGS10).
SELL at the close of the 4th-last trading day, BUY back at the close of the last day. 10 USD/bp, 3.7 USD costs."""
import pandas as pd, numpy as np
Y = pd.read_csv('fred_DGS10.csv', index_col=0, parse_dates=True).iloc[:, 0].apply(pd.to_numeric, errors='coerce').dropna(); idx = Y.index
last = pd.Series(idx, index=idx).groupby(idx.to_period('M')).max()
P = pd.Series({d: -(Y.loc[d] - Y.iloc[idx.get_loc(d) - 3]) * 1000 - 3.7 for d in last if d >= pd.Timestamp('1986-01-01')})
yr = P.groupby(P.index.year).sum()
s = []
for per, a, b in [('1986-95', 1986, 1995), ('1996-05', 1996, 2005), ('2006-15', 2006, 2015), ('2016-26', 2016, 2026)]:
    x = yr.loc[a:b]; m = P[(P.index.year >= a) & (P.index.year <= b)]
    s.append(dict(period=per, usd_per_year=round(x.mean()), worst_year=round(x.min()), years_up=f"{(x > 0).sum()}/{len(x)}", worst_month=round(m.min()), months_up=round((m > 0).mean(), 2)))
D = pd.DataFrame(s); print(D.to_string()); print('all years: mean %.0f, sd %.0f, Sharpe %.2f, up %d/%d' % (yr.mean(), yr.std(), yr.mean() / yr.std(), (yr > 0).sum(), len(yr)))
open('m7_tme_10y_years.md', 'w').write('# M7: tme on the 10-Year Yield future, 1 contract (12 Dec 2026)\n\n' + D.to_markdown(index=False) + f'\n\nAll {len(yr)} years: mean {yr.mean():.0f} USD, sd {yr.std():.0f}, yearly Sharpe {yr.mean() / yr.std():.2f}, years up {(yr > 0).sum()}/{len(yr)}\n\n' + yr.round(0).to_frame('usd').T.to_markdown() + '\n')
