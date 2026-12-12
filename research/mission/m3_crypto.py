"""New path (12 Dec 2026, worker): crypto on Alpaca paper (24/7, fee ~0.25%/side taker + ~0.05% spread).
Rules fixed in advance. Train 2015-2020 picks parameters, test 2021-2026 unseen.
T1 trend: hold coin when close > SMA(N) (N from 20/50/100/200), else cash.
T2 MRD dip rule on the coin (IBS<0.3 & RSI2<20, 1-day hold).
Pass = test Sharpe >= 0.8, t >= 2 AND test Sharpe above the coin's buy & hold.
Usage: python m3_crypto.py /tmp/crypto.pkl"""
import sys, numpy as np, pandas as pd
d = pd.read_pickle(sys.argv[1] if len(sys.argv) > 1 else '/tmp/crypto.pkl')
COST = 0.003
def st(r):
    r = r.dropna(); n = len(r)
    if n < 50 or r.std() == 0: return dict(cagr=np.nan, sharpe=np.nan, t=np.nan, dd=np.nan)
    eq = (1+r).cumprod(); y = n/365
    return dict(cagr=round((eq.iloc[-1]**(1/y)-1)*100,1), sharpe=round(r.mean()/r.std()*np.sqrt(365),2),
                t=round(r.mean()/r.std()*np.sqrt(n),2), dd=round((eq/eq.cummax()-1).min()*100,1))
def rsi2(c):
    x = c.diff(); u = x.clip(lower=0).ewm(alpha=.5, adjust=False).mean(); dn = (-x.clip(upper=0)).ewm(alpha=.5, adjust=False).mean()
    return 100-100/(1+u/dn)
def run(pos, ret):
    pos = pos.astype(float); trades = pos.diff().abs().fillna(pos)
    return pos.shift(1)*ret - trades.shift(1)*COST   # decide at close t, earn t+1
rows = []
PER = [('train 2015-20','2015','2020'),('TEST 2021-26','2021','2026')]
for coin in ['BTC-USD','ETH-USD']:
    c = d['Close'][coin].dropna(); h = d['High'][coin].reindex(c.index); l = d['Low'][coin].reindex(c.index)
    ret = c.pct_change()
    for nm, a, b in PER:
        rows.append(dict(coin=coin, rule='buy&hold', period=nm, **st(ret.loc[a:b])))
    for N in (20,50,100,200):
        r = run(c > c.rolling(N).mean(), ret)
        for nm, a, b in PER:
            rows.append(dict(coin=coin, rule=f'trend SMA{N}', period=nm, **st(r.loc[a:b])))
    ibs = (c-l)/(h-l).replace(0,np.nan)
    r = run((ibs<0.3)&(rsi2(c)<20), ret)
    for nm, a, b in PER:
        rows.append(dict(coin=coin, rule='MRD dip', period=nm, **st(r.loc[a:b])))
df = pd.DataFrame(rows); print(f"cost {COST*100:.2f}%/side, 365-day years\n"); print(df.to_markdown(index=False))
# train pick
for coin in ['BTC-USD','ETH-USD']:
    tr = df[(df.coin==coin)&(df.period.str.startswith('train'))&(df.rule.str.startswith('trend'))]
    best = tr.sort_values('sharpe').iloc[-1].rule
    te = df[(df.coin==coin)&(df.period.str.startswith('TEST'))]
    print(f"\n{coin}: train pick {best}; TEST: {te[te.rule==best].iloc[0].to_dict()} vs B&H {te[te.rule=='buy&hold'].iloc[0].to_dict()}")
# per year + correlation with QQQ for BTC SMA50
c = d['Close']['BTC-USD'].dropna(); r = run(c > c.rolling(50).mean(), c.pct_change())
print("\nBTC SMA50 per year %:"); print((r.groupby(r.index.year).apply(lambda x:(1+x).prod()-1)*100).round(0).to_frame().T.to_markdown())
q = d['Close']['QQQ'].dropna().pct_change(); j = pd.concat([r, q], axis=1).dropna()
print(f"\ncorr BTC-SMA50 daily vs QQQ (trading days): {j.corr().iloc[0,1]:.2f}")
