"""Equal-weight quarterly rebalance (13 Dec 2026, worker): RSP (S&P 500 equal weight) rebalances to equal weights after the
close of the 3rd Friday of Mar/Jun/Sep/Dec (same day as the S&P quarterly rebalance). Flow buys the quarter's losers / sells
winners -> losers may rise into the rebalance and reverse after. ETF proxy: RSP minus SPY (equal weight minus cap weight) over
days -5..-1, day 0, +1..+5 around each rebalance Friday. Halves 2004-14 / 2015-26. Pass = same sign, |t| >= 2 in both."""
import numpy as np, pandas as pd, yfinance as yf
px = yf.download(['RSP', 'SPY'], start='2003-06-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
d = (px['RSP'].pct_change() - px['SPY'].pct_change()).dropna(); idx = d.index
fr = []
for y in range(2004, 2027):
    for m in (3, 6, 9, 12):
        f = pd.Timestamp(y, m, 1); f = f + pd.Timedelta(days=(4 - f.weekday()) % 7 + 14)
        if f in idx: fr.append(idx.get_loc(f))
rows = []
for nm, lo, hi in [('-5..-1', -5, -1), ('0', 0, 0), ('+1..+5', 1, 5)]:
    for per, a, b in [('2004-14', 2004, 2014), ('2015-26', 2015, 2026)]:
        v = [d.iloc[i + lo:i + hi + 1].sum() for i in fr if a <= idx[i].year <= b and i + hi < len(d)]
        v = np.array(v) * 1e4
        rows.append(dict(window=nm, period=per, n=len(v), mean_bp=round(v.mean(), 1), t=round(v.mean() / v.std() * np.sqrt(len(v)), 2)))
o = pd.DataFrame(rows).to_markdown(index=False); print(o)
open('m3_rsp_rebal.md', 'w').write('# Equal-weight quarterly rebalance window (13 Dec 2026)\n\n' + __doc__ + '\n\n' + o + '\n')
