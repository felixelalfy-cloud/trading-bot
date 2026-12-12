"""13 Dec 2026 (worker): quarterly corporate tax days (15 Apr/Jun/Sep/Dec, next business day if closed) drain bank reserves into
the Treasury account (Sep 2019 repo spike). Do SPY/QQQ/TLT/IEF behave differently on days -2..+2 around them? Each day vs all
other days, 2003-14 / 2015-26."""
import pandas as pd, numpy as np, yfinance as yf
P = yf.download(['SPY', 'QQQ', 'TLT', 'IEF'], start='2003-01-01', auto_adjust=True, progress=False)['Close']; R = P.pct_change().dropna()
ix = R.index; tax = []
for yv in range(2003, 2027):
    for m in [4, 6, 9, 12]:
        i = ix.searchsorted(pd.Timestamp(yv, m, 15))
        if i < len(ix): tax.append(i)
rows = []
for s in R.columns:
    for k in range(-2, 3):
        pos = [i + k for i in tax if 0 <= i + k < len(ix)]
        on = pd.Series(False, ix); on.iloc[pos] = True
        for a, b in [('2003', '2014'), ('2015', '2026')]:
            x = R[s].loc[a:b]; o = on.loc[a:b]; w, z = x[o], x[~o]
            rows.append(dict(etf=s, day=k, period=f'{a}-{b}', n=len(w), bp=round(w.mean() * 1e4, 1), other=round(z.mean() * 1e4, 1),
                             t=round((w.mean() - z.mean()) / np.sqrt(w.var() / len(w) + z.var() / len(z)), 2)))
D = pd.DataFrame(rows); P2 = D.pivot_table(index=['etf', 'day'], columns='period', values='t'); print(P2.to_string())
open('m3_taxday.md', 'w').write("# Corporate tax days (15 Apr/Jun/Sep/Dec) (13 Dec 2026)\n\nt of day vs other days.\n\n" + P2.to_markdown() + "\n\n" + D.to_markdown(index=False) + "\n")
