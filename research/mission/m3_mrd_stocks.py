"""MRD dip rule on single large-cap stocks (12 Dec 2026, worker). New sleeve idea: more trades than 3 ETFs.
Rule fixed in advance: each close, candidates = close > SMA200 and IBS < 0.2 and RSI2 < 10; buy the 5 with the lowest RSI2,
20% each, hold 1 day (exit next close unless still a top-5 candidate). Cost 0.03%/side (+0.02 slippage = 0.05%).
Universes: 107 live PEAD names (survivorship!) and ~239 unseen names. Periods 2005-15 / 2016-26.
Pass = Sharpe >= 0.8 and alpha t vs QQQ >= 2 on the UNSEEN universe in both periods."""
import sys, numpy as np, pandas as pd, yfinance as yf, os
COST = 0.0005
def rsi2(c):
    x = c.diff(); u = x.clip(lower=0).ewm(alpha=.5, adjust=False).mean(); dn = (-x.clip(upper=0)).ewm(alpha=.5, adjust=False).mean()
    return 100-100/(1+u/dn)
def load(syms, tag):
    f = f'/tmp/w/stk_{tag}.pkl'
    if os.path.exists(f): return pd.read_pickle(f)
    d = yf.download(syms + ['QQQ'], start='2003-06-01', end='2026-12-12', auto_adjust=True, progress=False, threads=True)
    d.to_pickle(f); return d
def run(d, syms):
    C, H, L = d['Close'][syms], d['High'][syms], d['Low'][syms]
    ibs = (C-L)/(H-L).replace(0, np.nan); r2 = C.apply(rsi2); sma = C.rolling(200).mean()
    cand = (C > sma) & (ibs < .2) & (r2 < 10)
    score = r2.where(cand)
    rank = score.rank(axis=1, method='first')
    w = (rank <= 5).astype(float) * 0.2
    ret = C.pct_change()
    turn = w.diff().abs().sum(axis=1).fillna(0)
    r = (w.shift(1)*ret).sum(axis=1) - turn.shift(1)*COST
    return r, w.sum(axis=1)
def st(r, q):
    r = r.dropna(); n = len(r); eq = (1+r).cumprod()
    j = pd.concat([r, q], axis=1).dropna(); X = np.c_[np.ones(len(j)), j.iloc[:,1]]
    b, res = np.linalg.lstsq(X, j.iloc[:,0], rcond=None)[:2]
    e = j.iloc[:,0] - X@b; se = np.sqrt(e.var()/len(j)); 
    return dict(cagr=round((eq.iloc[-1]**(252/n)-1)*100,1), sharpe=round(r.mean()/r.std()*np.sqrt(252),2),
                t=round(r.mean()/r.std()*np.sqrt(n),2), dd=round((eq/eq.cummax()-1).min()*100,1),
                beta=round(b[1],2), alpha_yr=round(b[0]*252*100,1), alpha_t=round(b[0]/se,2))
a = sorted(pd.read_csv('research/mission/pead_events.csv').sym.unique())
b = sorted(set(pd.read_csv('research/mission/pead_events_wide.csv').sym.unique()) - set(a))
rows = []
for tag, syms in [('live107', a), ('unseen', b)]:
    d = load(syms, tag); syms = [s for s in syms if s in d['Close'].columns and d['Close'][s].notna().sum() > 500]
    r, ex = run(d, syms); q = d['Close']['QQQ'].pct_change()
    for nm, x, y in [('2005-15','2005','2015'), ('2016-26','2016','2026')]:
        rows.append(dict(universe=f'{tag} ({len(syms)})', period=nm, expo=round(ex.loc[x:y].mean()*100), **st(r.loc[x:y], q.loc[x:y])))
    yr = r.loc['2005':].groupby(r.loc['2005':].index.year).apply(lambda z: (1+z).prod()-1)*100
    print(f'{tag} per year %:'); print(yr.round(0).to_frame().T.to_markdown()); print()
print(pd.DataFrame(rows).to_markdown(index=False))
