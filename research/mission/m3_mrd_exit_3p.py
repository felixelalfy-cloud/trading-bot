"""3-period rerun incl. dot-com 2000-04 (12 Dec 2026). MRD exit variants (12 Dec 2026, worker). Entry = live rule (IBS<0.3 or (RSI2<20 & >SMA200)), at the close.
Live exit: next close unless entry signal again (max_hold 1). Variants hold longer:
 A close > yesterday's high, B RSI2 > 70, C close > SMA5, each with max 5 days; D fixed 3 days; E fixed 5 days.
Rule set in advance: switch only if a variant beats live by >= 0.05 Sharpe in BOTH 2005-15 and 2016-26. Cost 0.03%/side.
1/3 capital per ETF QQQ/SMH/XLK."""
import numpy as np, pandas as pd, yfinance as yf
S = ['QQQ','SMH','XLK']; COST = 0.0003
d = yf.download(S, start='1998-01-01', end='2026-12-12', auto_adjust=True, progress=False)
def rsi2(c):
    x = c.diff(); u = x.clip(lower=0).ewm(alpha=.5, adjust=False).mean(); dn = (-x.clip(upper=0)).ewm(alpha=.5, adjust=False).mean()
    return 100-100/(1+u/dn)
def leg(s, mode):
    c, h, l = d['Close'][s].dropna(), d['High'][s].dropna(), d['Low'][s].dropna()
    ibs = (c-l)/(h-l).replace(0, np.nan); r2 = rsi2(c); sma = c.rolling(200).mean(); s5 = c.rolling(5).mean()
    entry = ((ibs < .3) | ((r2 < 20) & (c > sma))).values
    pos = np.zeros(len(c)); held = 0; on = False
    for i in range(len(c)):
        if on:
            held += 1
            if entry[i]: held = 0 if mode == 'live' else held   # live resets on re-signal
            if mode == 'live': ex = not entry[i]
            elif mode == 'A': ex = (c.iloc[i] > h.iloc[i-1]) or held >= 5
            elif mode == 'B': ex = (r2.iloc[i] > 70) or held >= 5
            elif mode == 'C': ex = (c.iloc[i] > s5.iloc[i]) or held >= 5
            elif mode == 'D': ex = held >= 3 and not entry[i]
            elif mode == 'E': ex = held >= 5 and not entry[i]
            if ex: on = False
        if not on and entry[i]: on = True; held = 0
        pos[i] = on
    pos = pd.Series(pos, c.index); ret = c.pct_change()
    tr = pos.diff().abs().fillna(pos)
    return pos.shift(1)*ret - tr.shift(1)*COST, pos
def st(r):
    r = r.dropna(); n = len(r); eq = (1+r).cumprod()
    return dict(cagr=round((eq.iloc[-1]**(252/n)-1)*100,1), sharpe=round(r.mean()/r.std()*np.sqrt(252),2),
                t=round(r.mean()/r.std()*np.sqrt(n),2), dd=round((eq/eq.cummax()-1).min()*100,1))
rows = []
for mode in ['live','A','B','C','D','E']:
    L = [leg(s, mode) for s in S]
    r = pd.concat([x[0] for x in L], axis=1).mean(axis=1); expo = pd.concat([x[1] for x in L], axis=1).mean(axis=1)
    for nm, a, b in [('2000-04','2000','2004'), ('2005-15','2005','2015'), ('2016-26','2016','2026')]:
        rows.append(dict(exit=mode, period=nm, expo=round(expo.loc[a:b].mean()*100), **st(r.loc[a:b])))
df = pd.DataFrame(rows); print(df.to_markdown(index=False))
p = df.pivot(index='exit', columns='period', values='sharpe'); base = p.loc['live']
print('\nSharpe vs live:'); print((p - base).round(2).to_markdown())
win = []
print('\nVariants beating live by >= 0.05 in BOTH periods:', win or 'none -> keep live exit')
