"""13 Dec 2026 (worker): is the month-end bond-index-extension effect global? Last 3 trading days of each month vs other days,
daily returns of local government-bond ETFs (yfinance, auto-adjusted; days with stale quotes = 0 return dropped).
If UK gilts / German Bunds / JGBs show it too, the tme mechanism (index extension) is confirmed beyond US Treasuries."""
import pandas as pd, numpy as np, yfinance as yf
T = {'IGLT.L': 'UK gilts', 'GLTL.L': 'UK long gilts (if exists)', 'DBXG.DE': 'German govt 10-15y? (Xetra)', 'EXHE.DE': 'German govt long (Xetra)',
     'IBGL.L': 'Euro govt long 15-30y', 'SEGA.L': 'Euro govt all', '2510.T': 'JGB (NEXT FUNDS)', 'XGB.TO': 'Canada govt', 'TLT': 'US (reference)'}
rows = []
for s, name in T.items():
    try:
        p = yf.download(s, start='2005-01-01', auto_adjust=True, progress=False)['Close'].squeeze().dropna()
    except Exception as e: print(s, e); continue
    if len(p) < 500: print(s, 'no data'); continue
    r = p.pct_change().dropna(); r = r[r != 0]
    ix = p.index; last3 = set()
    for _, d in pd.Series(ix, ix).groupby([ix.year, ix.month]):
        if len(d) >= 10: last3 |= set(d.iloc[-3:])
    for a, b in [('2005', '2015'), ('2016', '2026')]:
        x = r.loc[a:b]
        if len(x) < 300: continue
        on = x.index.isin(list(last3)); w, o = x[on], x[~on]
        t = (w.mean() - o.mean()) / np.sqrt(w.var() / len(w) + o.var() / len(o))
        rows.append(dict(etf=s, market=name, period=f'{a}-{b}', days=len(x), win_bp=round(w.mean() * 1e4, 2), other_bp=round(o.mean() * 1e4, 2), diff_t=round(t, 2)))
D = pd.DataFrame(rows); print(D.to_string())
open('m3_tme_global.md', 'w').write("# Month-end effect in non-US government bonds (13 Dec 2026)\n\nLast 3 trading days vs other days, daily ETF returns.\n\n" + D.to_markdown(index=False) + "\n")
