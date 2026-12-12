"""Option D vol-target variants (12 Dec 2026, worker): Nasdaq part target 15% (live plan) vs 20% / 25%, mix 50/50 and 70/30.
Rule: prefer a variant only if Sharpe within 0.05 of 15% in BOTH periods and CAGR higher. Original doc:
12 Dec 2026 (worker) M5/M7 prep: low-turnover mix for the ~1,000 EUR IBKR account.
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
        q = min(1.0, TGT / vol.loc[d]) if vol.loc[d] > 0 else 0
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
for mixn, mix in [('50/50', {'D': 0.5, 'ROT': 0.5}), ('70/30', {'D': 0.7, 'ROT': 0.3})]:
    for TGT in (0.15, 0.20, 0.25):
        T = targets(mix); r, tk = run(T, 0.10, 1000, 1.40)
        for per, a, b in [('2005-15', '2005', '2015'), ('2016-26', '2016', '2026')]:
            yrs = int(b) - int(a) + 1
            out.append(dict(mix=mixn, vol_target=f'{TGT*100:.0f}%', period=per, **stats(r.loc[a:b]), tickets_yr=round(tk.loc[a:b].sum() / yrs, 1)))
print(pd.DataFrame(out).to_markdown(index=False))
