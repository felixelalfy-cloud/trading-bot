"""DOT-COM RERUN (12 Dec 2026, worker): option D in 2000-04 with proxies TLT->VUSTX, GLD->GC=F, SHY->VFISX. Original doc:
12 Dec 2026 (worker) M5/M7 prep: low-turnover mix for the ~1,000 EUR IBKR account.
Monthly decisions only. Sleeves (fixed in advance):
  D  = vol-managed Nasdaq: weight min(1, 15% / 21d realized vol of QQQ), rest money market (SHY proxy)
  ROT= better of TLT/GLD by 6m return if > 0, else money market
Mix = 50% D + 50% ROT. Trade an asset only if its target weight moved > band (default 10 pts) -> few tickets.
Costs: fixed fee per ticket F EUR on account A EUR + 0.05% spread. USD returns (EUR/USD effect ignored; UCITS twins in EUR
carry it, it is common to all variants). Periods 2005-15 / 2016-26."""
import numpy as np, pandas as pd, yfinance as yf
from lib import stats, alpha
px = yf.download(['QQQ','VUSTX','GC=F','VFISX'], start='1999-03-01', end='2015-12-31', auto_adjust=True, progress=False)['Close']
px = px.rename(columns={'VUSTX':'TLT','GC=F':'GLD','VFISX':'SHY'}).ffill()
px = px[px.QQQ.notna()]
R = px.pct_change(); idx = px.index
me = px.resample('ME').last().index
me = [idx[idx <= d][-1] for d in me]
vol = R['QQQ'].rolling(21).std() * np.sqrt(252); mom = px / px.shift(126) - 1
def targets(mix):
    rows = {}
    for d in me:
        q = min(1.0, 0.15 / vol.loc[d]) if vol.loc[d] > 0 else 0
        w = {'QQQ': 0.0, 'TLT': 0.0, 'GLD': 0.0, 'SHY': 0.0}
        dW = mix['D']; w['QQQ'] += dW * q; w['SHY'] += dW * (1 - q)
        rW = mix['ROT']; m = mom.loc[d, ['TLT', 'GLD']].dropna(); m = m[m > 0]
        if len(m): w[m.idxmax()] += rW
        else: w['SHY'] += rW
        w['QQQ'] += mix.get('QQQ', 0)
        rows[d] = w
    return pd.DataFrame(rows).T
def run(T, band, A, F, spread=0.0005):
    held = None; rows = []; tickets = pd.Series(0, index=T.index)
    for d, w in T.iterrows():
        if held is None: held = w.copy(); tickets[d] = int((w > 0).sum())
        else:
            ch = (w - held).abs() > band
            ch['SHY'] = False                       # money market is the residual, not traded separately
            if ch.any():
                n = int(ch.sum()); held[ch] = w[ch]; held['SHY'] = max(0.0, 1 - held.drop('SHY').sum()); tickets[d] = n + 1
        rows.append(held.copy())
    W = pd.DataFrame(rows, index=T.index).reindex(idx).ffill().shift(1).fillna(0)
    r = (W * R[W.columns]).sum(axis=1)
    dw = W.diff().abs().sum(axis=1).fillna(0)
    tk = tickets.reindex(idx).fillna(0).shift(1).fillna(0)
    return r - dw * spread - tk * F / A, tickets

q = R['QQQ']; out = []
for nm, mix in [('QQQ buy & hold', {'D': 0, 'ROT': 0, 'QQQ': 1.0}), ('D vol-managed Nasdaq', {'D': 1.0, 'ROT': 0}),
                ('ROT alone', {'D': 0, 'ROT': 1.0}), ('MIX 50/50 (option D)', {'D': 0.5, 'ROT': 0.5})]:
    T = targets(mix).loc['2000':]; r, tk = run(T, 0.10, 1000, 1.40)
    for per, a, b in [('2000-02', '2000', '2002'), ('2000-04', '2000', '2004'), ('2005-15 check', '2005', '2015')]:
        out.append(dict(name=nm, period=per, **stats(r.loc[a:b])))
print(pd.DataFrame(out).to_markdown(index=False))
T = targets({'D': 0.5, 'ROT': 0.5}).loc['2000':]; r, tk = run(T, 0.10, 1000, 1.40)
y = r.loc['2000':'2004']; print('\noption D per year %:'); print((y.groupby(y.index.year).apply(lambda z: (1+z).prod()-1)*100).round(1).to_frame().T.to_markdown())
