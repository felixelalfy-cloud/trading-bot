"""13 Dec 2026 (worker): US-listed (Alpaca-tradable) non-US govt bond ETFs in the month-end window: BNDX (hedged intl agg),
IGOV / BWX (unhedged intl treasuries). Window stats (last 3 days vs other) and add-on value next to VGLT tme:
tme leg P&L = 0.5 * VGLT window return, alternative = 0.5*VGLT + 0.25*X, net 0.03%/side. Judge per half 2013-19 / 2020-26."""
import pandas as pd, numpy as np, yfinance as yf
S = ['BNDX', 'IGOV', 'BWX', 'VGLT']
P = yf.download(S, start='2007-01-01', auto_adjust=True, progress=False)['Close']
R = P.pct_change()
ix = R.index; win = pd.Series(False, ix)
for _, d in pd.Series(ix, ix).groupby([ix.year, ix.month]):
    if len(d) >= 10: win.loc[d.iloc[-3:]] = True
rows = []
for s in S:
    for a, b in [('2008', '2015'), ('2016', '2026')]:
        x = R[s].loc[a:b].dropna()
        if len(x) < 300: continue
        on = win.reindex(x.index); w, o = x[on], x[~on]
        rows.append(dict(etf=s, period=f'{a}-{b}', win_bp=round(w.mean() * 1e4, 2), other_bp=round(o.mean() * 1e4, 2),
                         diff_t=round((w.mean() - o.mean()) / np.sqrt(w.var() / len(w) + o.var() / len(o)), 2)))
D = pd.DataFrame(rows); print(D.to_string())
# monthly window P&L of the sleeve, VGLT alone vs + X
cost = 2 * 0.0003
m = R[win].groupby([R[win].index.year, R[win].index.month]).apply(lambda g: (1 + g).prod() - 1)
out = []
for x in ['BNDX', 'IGOV', 'BWX']:
    for a, b in [(2013, 2019), (2020, 2026)]:
        mm = m[(m.index.get_level_values(0) >= a) & (m.index.get_level_values(0) <= b)].dropna(subset=['VGLT', x])
        base = 0.5 * (mm.VGLT - cost); alt = base + 0.25 * (mm[x] - cost)
        out.append(dict(addon=x, period=f'{a}-{b}', months=len(mm), corr=round(mm.VGLT.corr(mm[x]), 2), x_mean_bp=round((mm[x] - cost).mean() * 1e4, 1),
                        base_sr=round(base.mean() / base.std() * np.sqrt(12), 2), alt_sr=round(alt.mean() / alt.std() * np.sqrt(12), 2),
                        base_pct_yr=round(base.mean() * 1200, 2), alt_pct_yr=round(alt.mean() * 1200, 2)))
O = pd.DataFrame(out); print(O.to_string())
open('m3_tme_intl_us.md', 'w').write("# Month-end window in US-listed intl bond ETFs (13 Dec 2026)\n\n" + D.to_markdown(index=False) +
  "\n\n## tme sleeve: 0.5 VGLT vs + 0.25 X (window-only monthly P&L, net 0.03%/side)\n\n" + O.to_markdown(index=False) + "\n")
