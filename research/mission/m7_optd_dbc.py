"""L3: option D rotation leg with a 3rd candidate: broad commodities (DBC; UCITS twin e.g. iShares Diversified Commodity
Swap ICOM / Xtrackers XDBC exist). Live rule: 50% Nasdaq vol-managed (15% target) + 50% best of TLT/GLD by 126d if > 0.
Variant: best of TLT/GLD/DBC. Monthly, 10-pt band, 1.40 EUR/ticket on 1k + 0.05% spread (via optd_shadow.run logic)."""
import sys, os, numpy as np, pandas as pd, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0, 'tools'); import yfdl
px = yfdl.close(['QQQ', 'TLT', 'GLD', 'SHY', 'DBC'], start='2006-02-01')
def weights(px, cands):
    R = px.pct_change(); idx = px.index
    vol = R['QQQ'].rolling(21).std() * np.sqrt(252); mom = px / px.shift(126) - 1
    me = [idx[idx <= d][-1] for d in px.resample('ME').last().index[:-1]]
    rows = {}
    for d in me:
        if np.isnan(vol.loc[d]): continue
        q = min(1.0, 0.15 / vol.loc[d]); w = dict.fromkeys(px.columns, 0.0); w['QQQ'] = 0.5 * q; w['SHY'] = 0.5 * (1 - q)
        m = mom.loc[d, cands].dropna(); m = m[m > 0]
        if len(m): w[m.idxmax()] += 0.5
        else: w['SHY'] += 0.5
        rows[d] = w
    return pd.DataFrame(rows).T
def run(cands, band=0.10, acct=1000.0, fee=1.40, spread=0.0005):
    T = weights(px, cands); held = None; out = []; tk = {}
    for d, w in T.iterrows():
        if held is None: held = w.copy(); tk[d] = int((w > 0).sum())
        else:
            ch = (w - held).abs() > band; ch['SHY'] = False
            if ch.any(): held[ch] = w[ch]; held['SHY'] = max(0.0, 1 - held.drop('SHY').sum()); tk[d] = int(ch.sum()) + 1
        out.append(held.copy())
    W = pd.DataFrame(out, index=T.index).reindex(px.index).ffill().shift(1).fillna(0)
    R = px.pct_change().fillna(0)
    r = (W * R[W.columns]).sum(axis=1) - W.diff().abs().sum(axis=1).fillna(0) * spread
    return r - pd.Series(tk).reindex(px.index).fillna(0).shift(1).fillna(0) * fee / acct
def st(r):
    r = r[r != 0].dropna() if False else r.dropna(); x = r - px['SHY'].pct_change().reindex(r.index).fillna(0)
    eq = (1 + r).cumprod()
    return f"CAGR {(eq.iloc[-1]**(252/len(r))-1)*100:5.1f}%  Sharpe {x.mean()/x.std()*np.sqrt(252):4.2f}  maxDD {((eq/eq.cummax())-1).min()*100:6.1f}%"
live = run(['TLT', 'GLD']); var = run(['TLT', 'GLD', 'DBC'])
out = ['# L3 option D rotation with commodities (DBC) as 3rd candidate', '']
for a, b in [('2007', '2016'), ('2017', '2026'), ('2022', '2022')]:
    out.append(f"{a}-{b} live TLT/GLD     {st(live[a:b])}")
    out.append(f"{a}-{b} + DBC            {st(var[a:b])}")
    d = (var - live)[a:b]; out.append(f"   diff {d.mean()*25200:5.2f}%/yr t {d.mean()/d.std()*np.sqrt(len(d)):5.2f}")
print('\n'.join(out)); open('research/mission/m7_optd_dbc.md', 'w').write('\n'.join(out) + '\n')
yr = (var - live).groupby(var.index.year).sum() * 100
line = 'per-year diff (pts): ' + ', '.join(f"{y} {v:+.1f}" for y, v in yr.items())
d = (var - live)['2017':'2026']; d = d[~d.index.year.isin([2021, 2022])]
line2 = f"2017-26 without 2021-22: {d.mean()*25200:+.2f}%/yr t {d.mean()/d.std()*np.sqrt(len(d)):.2f}"
print(line); print(line2); open('research/mission/m7_optd_dbc.md', 'a').write(line + '\n' + line2 + '\n')
