"""M1 (12 Dec 2026): independent check of the MRD rule that survived the 7 Dec brute force.
Rule: at the close, if close > SMA200 and IBS < 0.3 and RSI(2) < 20 -> buy; sell next close
(the live engine exits on IBS > 0.7 or after 1 day = next close in practice).
Key test: the original backtest used 2016-2026. 2005-2015 was never seen -> true out-of-sample.
Also unseen symbols (SPY, IWM). Costs per side as argument. Daily data (entry at the close, live enters at 15:50)."""
import sys, numpy as np, pandas as pd
px = pd.read_pickle(sys.argv[1] if len(sys.argv) > 1 else '/tmp/px.pkl')
C, H, L = px['Close'], px['High'], px['Low']

def rsi2(c):
    d = c.diff(); up = d.clip(lower=0); dn = -d.clip(upper=0)
    au = up.ewm(alpha=1/2, adjust=False).mean(); ad = dn.ewm(alpha=1/2, adjust=False).mean()
    return 100 - 100 / (1 + au / ad)

def sig(s, ibs_t=0.3, rsi_t=20, trend=True):
    c, h, l = C[s], H[s], L[s]
    ibs = (c - l) / (h - l).replace(0, np.nan)
    ok = (ibs < ibs_t) & (rsi2(c) < rsi_t)
    if trend: ok &= c > c.rolling(200).mean()
    return ok

def stats(r, name):
    r = r.dropna(); n = len(r)
    if n < 50 or r.std() == 0: return dict(name=name)
    eq = (1 + r).cumprod(); yrs = n / 252
    cagr = eq.iloc[-1] ** (1 / yrs) - 1
    sh = r.mean() / r.std() * np.sqrt(252)
    dd = (eq / eq.cummax() - 1).min()
    t = r.mean() / r.std() * np.sqrt(n)
    return dict(name=name, cagr=round(cagr*100,1), sharpe=round(sh,2), maxdd=round(dd*100,1), t=round(t,2),
                expo=round((r != 0).mean()*100,1))

def portfolio(syms, cost, **kw):
    legs = []
    for s in syms:
        ret = C[s].pct_change().shift(-1)          # next-day return, decided at today's close
        on = sig(s, **kw)
        leg = (ret - 2*cost).where(on, 0.0)          # round trip each signal day (conservative: no overlap savings)
        legs.append(leg)
    return pd.concat(legs, axis=1).mean(axis=1)      # equal weight, 1/n capital per symbol

cost = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0003
rows = []
for per, a, b in [('2005-2015 (UNSEEN)', '2005', '2015'), ('2016-2026 (original)', '2016', '2026'), ('all', '2005', '2026')]:
    for syms in (['QQQ','SMH','XLK'], ['SPY','IWM'], ['QQQ']):
        r = portfolio(syms, cost).loc[a:b]
        rows.append({**stats(r, '+'.join(syms)), 'period': per})
    bh = C['QQQ'].pct_change().loc[a:b]
    rows.append({**stats(bh, 'QQQ buy&hold'), 'period': per})
df = pd.DataFrame(rows)[['period','name','cagr','sharpe','maxdd','t','expo']]
print(f"cost {cost*100:.3f}%/side\n"); print(df.to_markdown(index=False))

# yearly table, original basket
r = portfolio(['QQQ','SMH','XLK'], cost)
yr = r.groupby(r.index.year).apply(lambda x: (1+x).prod()-1)*100
print("\nper year % (QQQ+SMH+XLK):"); print(yr.round(1).to_frame('ret').T.to_markdown())
# parameter neighbourhood on unseen period
print("\nparameter neighbourhood, 2005-2015, QQQ+SMH+XLK:")
g = []
for it in (0.2, 0.3, 0.4):
    for rt in (10, 20, 30):
        for tr in (True, False):
            r = portfolio(['QQQ','SMH','XLK'], cost, ibs_t=it, rsi_t=rt, trend=tr).loc['2005':'2015']
            s = stats(r, ''); g.append(dict(ibs=it, rsi=rt, sma200=tr, sharpe=s.get('sharpe'), t=s.get('t'), cagr=s.get('cagr')))
print(pd.DataFrame(g).to_markdown(index=False))
