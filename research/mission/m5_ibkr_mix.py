"""12 Dec 2026 (worker) M5/M7 prep: low-turnover mix for the ~1,000 EUR IBKR account.
Monthly decisions only. Sleeves (fixed in advance):
  D  = vol-managed Nasdaq: weight min(1, 15% / 21d realized vol of QQQ), rest money market (SHY proxy)
  ROT= better of TLT/GLD by 6m return if > 0, else money market
Mix = 50% D + 50% ROT. Trade an asset only if its target weight moved > band (default 10 pts) -> few tickets.
Costs: fixed fee per ticket F EUR on account A EUR + 0.05% spread. USD returns (EUR/USD effect ignored; UCITS twins in EUR
carry it, it is common to all variants). Periods 2005-15 / 2016-26."""
import numpy as np, pandas as pd, yfinance as yf
from lib import stats, alpha
px = yf.download(['QQQ','TLT','GLD','SHY','SPY'], start='2003-01-01', auto_adjust=True, progress=False)['Close']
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
cases = [('QQQ buy & hold (1 order)', {'D': 0, 'ROT': 0, 'QQQ': 1.0}), ('D vol-managed Nasdaq', {'D': 1.0, 'ROT': 0}),
         ('ROT alone', {'D': 0, 'ROT': 1.0}), ('MIX 50% D + 50% ROT', {'D': 0.5, 'ROT': 0.5}), ('MIX 70% D + 30% ROT', {'D': 0.7, 'ROT': 0.3})]
for A, F in [(1000, 1.40), (2000, 1.40), (1000, 0.0)]:
    for nm, mix in cases:
        T = targets(mix); r, tk = run(T, 0.10, A, F)
        for per, a, b in [('2005-15', '2005', '2015'), ('2016-26', '2016', '2026')]:
            x = r.loc[a:b]; yrs = (pd.Timestamp(b + '-12-31') - pd.Timestamp(a)).days / 365.25
            out.append(dict(account=A, fee=F, name=nm, period=per, **stats(x), **alpha(x, q.loc[a:b]),
                            tickets_yr=round(tk.loc[a:b].sum() / yrs, 1)))
D = pd.DataFrame(out)
T = targets({'D': 0.5, 'ROT': 0.5}); r, tk = run(T, 0.10, 1000, 1.40)
yr = pd.DataFrame({'MIX 50/50': r, 'QQQ': q}).loc['2005':]
yr = yr.groupby(yr.index.year).apply(lambda z: (1 + z).prod() - 1).mul(100).round(1)
now = T.iloc[-1].round(3).to_dict()
md = ["# M5/M7 prep: low-turnover mix for the ~1,000 EUR IBKR account\n",
      "Monthly, 10-pt rebalance band, fee per ticket on the account size + 0.05% spread. USD returns.\n",
      D.to_markdown(index=False), "\n## Per year %, MIX 50/50 at 1,000 EUR / 1.40 EUR fee\n", yr.T.to_markdown(),
      f"\n\nTarget weights at the last month-end ({T.index[-1].date()}): {now}\n"]
open('m5_ibkr_mix.md', 'w').write("\n".join(md)); print("\n".join(md))
