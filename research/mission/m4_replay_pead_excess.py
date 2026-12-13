"""PEAD sleeve in the live-code replay 2023-26: raw vs SPY-hedged P&L (13 Dec 2026, worker).
Replay showed PEAD +10.5%/yr of the account; how much is just market beta (2023-26 bull market) and how much is edge?"""
import numpy as np, pandas as pd, yfinance as yf
pe = pd.read_pickle('/tmp/claude-0/pead_hold.pkl'); raw = pd.read_pickle('/tmp/claude-0/pead_px.pkl')
A = raw['Adj Close']; R = A.pct_change().shift(-1)
W = pd.DataFrame({pd.Timestamp(D): {s: (f or 0.1) for s, (sid, f) in h.items()} for D, h in pe.items()}).T.fillna(0.0).sort_index()
Rr = R.reindex(index=W.index, columns=W.columns).fillna(0.0); spy = R['SPY'].reindex(W.index).fillna(0.0)
c = W.diff().abs().fillna(W).sum(axis=1) * 0.0003
x = (W * Rr).sum(axis=1) - c; g = W.sum(axis=1); xh = x - g * spy
beta = np.cov(x, spy)[0, 1] / spy.var()
rows = []
for per in ['2023', '2024', '2025', '2026', 'all']:
    a = x if per == 'all' else x.loc[per]; b = xh if per == 'all' else xh.loc[per]
    rows.append(dict(period=per, raw_pct=round(a.sum() * 100 / (len(a) / 252), 2), hedged_pct=round(b.sum() * 100 / (len(b) / 252), 2),
                     hedged_t=round(b.mean() / b.std() * np.sqrt(len(b)), 2), avg_gross=round(g.loc[a.index].mean(), 2)))
o = pd.DataFrame(rows).to_markdown(index=False); txt = f'PEAD sleeve beta to SPY {beta:.2f} (of the account). Per year = % of the account per year.'
print(o); print(txt)
open('m4_replay_pead_excess.md', 'w').write('# PEAD in the live-code replay: raw vs SPY-hedged (13 Dec 2026)\n\n' + __doc__ + '\n\n' + o + '\n\n' + txt + '\n')
