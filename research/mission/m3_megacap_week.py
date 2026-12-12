"""Index drift around mega-cap earnings (12 Dec 2026, worker). Rule fixed in advance: hold QQQ from the close 2 trading days before
the first of AAPL/MSFT/AMZN/GOOGL/META/NVDA reports in a season until the close after the last one reports (~1-2 weeks, 4x/yr).
Dates from pead_events.csv (reaction days). Compare per-day QQQ return in-window vs out. Periods 2005-15 / 2016-26. Pass = t >= 2 both."""
import numpy as np, pandas as pd, yfinance as yf
ev = pd.read_csv('pead_events.csv', parse_dates=['day'])
big = ev[ev.sym.isin(['AAPL','MSFT','AMZN','GOOGL','META','NVDA'])].copy()
q = yf.download('QQQ', start='2004-01-01', end='2026-12-12', auto_adjust=True, progress=False)['Close'].squeeze()
r = q.pct_change(); idx = q.index
big['season'] = big.day.dt.to_period('Q')
inwin = pd.Series(False, idx)
for s, g in big.groupby('season'):
    if len(g) < 3: continue
    a = idx.searchsorted(g.day.min()); b = idx.searchsorted(g.day.max())
    inwin.iloc[max(a - 2, 0) + 1: min(b + 1, len(idx) - 1) + 1] = True   # returns earned from a-2 close to b close
rows = []
for per, a, b in [('2005-15','2005','2015'), ('2016-26','2016','2026')]:
    x = r.loc[a:b]; m = inwin.loc[a:b]
    i, o = x[m].dropna(), x[~m].dropna()
    se = np.sqrt(i.var()/len(i) + o.var()/len(o))
    rows.append(dict(period=per, days_in=len(i), in_bp=round(i.mean()*1e4, 1), out_bp=round(o.mean()*1e4, 1),
                     diff_t=round((i.mean() - o.mean())/se, 2), in_sharpe=round(i.mean()/i.std()*np.sqrt(252), 2), out_sharpe=round(o.mean()/o.std()*np.sqrt(252), 2)))
print(pd.DataFrame(rows).to_markdown(index=False))
