"""Month-end pension rebalancing flow (12 Dec 2026, worker). Idea (Harvey et al. 2025): when stocks beat bonds during the month,
balanced funds sell stocks in the last days of the month -> stocks weak; the reverse when stocks lagged.
Rule fixed in advance: at the close 5 trading days before month end, spread = SPY month-to-date return - TLT MTD.
 Long-only: spread < 0 -> hold SPY (or QQQ) until the month's last close, else cash.  L/S: long SPY/short TLT (sign of -spread).
Cost 0.03%/side. Periods 2005-15 / 2016-26. Pass = Sharpe >= 0.8 and t >= 2 in both."""
import numpy as np, pandas as pd, yfinance as yf
d = yf.download(['SPY','QQQ','TLT'], start='2003-01-01', end='2026-12-12', auto_adjust=True, progress=False)['Close'].dropna()
r = d.pct_change(); COST = 0.0003
m = d.index.to_period('M')
first = d.groupby(m).head(1).index; last = d.groupby(m).tail(1).index
pos_in_month = d.groupby(m).cumcount(ascending=False)   # 0 = last day
prev_close_month = d.groupby(m).transform('first') / (1 + r.groupby(m).transform('first'))  # close before month start
mtd = d / prev_close_month - 1
spread = mtd['SPY'] - mtd['TLT']
sig_day = pos_in_month == 5
rows = []; events = []
for v, (asset, mode) in {'long SPY if spread<0': ('SPY','lo'), 'long QQQ if spread<0': ('QQQ','lo'),
                         'L/S SPY-TLT by -spread': ('SPY','ls'), 'always long SPY last 5d': ('SPY','all')}.items():
    w = pd.Series(np.nan, d.index)
    s = spread.where(sig_day)
    if mode == 'lo': w[sig_day] = (s[sig_day] < 0).astype(float)
    elif mode == 'ls': w[sig_day] = -np.sign(s[sig_day])
    else: w[sig_day] = 1.0
    w[pos_in_month == 0] = 0.0          # flat after the last close
    w = w.ffill().fillna(0)
    if mode == 'ls': ret = w.shift(1)*(r['SPY'] - r['TLT']); tc = w.diff().abs().fillna(0)*2*COST
    else: ret = w.shift(1)*r[asset]; tc = w.diff().abs().fillna(0)*COST
    ret = ret - tc.shift(1).fillna(0)
    for nm, a, b in [('2005-15','2005','2015'), ('2016-26','2016','2026')]:
        x = ret.loc[a:b]; n = len(x); eq = (1+x).cumprod()
        # per-event t (monthly sums on active months)
        ev = x.groupby(x.index.to_period('M')).sum(); ev = ev[ev != 0]
        rows.append(dict(variant=v, period=nm, cagr=round((eq.iloc[-1]**(252/n)-1)*100,1),
                         sharpe=round(x.mean()/x.std()*np.sqrt(252),2), t_daily=round(x.mean()/x.std()*np.sqrt(n),2),
                         events=len(ev), mean_bp=round(ev.mean()*1e4), t_events=round(ev.mean()/ev.std()*np.sqrt(len(ev)),2),
                         dd=round((eq/eq.cummax()-1).min()*100,1)))
print(pd.DataFrame(rows).to_markdown(index=False))
