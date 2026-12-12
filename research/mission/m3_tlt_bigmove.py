"""12 Dec 2026 (worker): convexity-hedging momentum in long Treasuries? After a big TLT day (|ret| > 1.5 x 60d stdev),
do the next 1 / 3 days continue in the same direction? Fixed in advance. Signed next returns (direction of the big day).
TLT 2003-26 and VUSTX 1987-2002 (unseen). Cost not included (pure sign check first)."""
import pandas as pd, numpy as np, yfinance as yf
px = yf.download(['TLT', 'VUSTX'], start='1986-06-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']; R = px.pct_change()
rows = []
for s, a0, b0 in [('VUSTX', '1987', '2002'), ('TLT', '2003', '2026')]:
    r = R[s].dropna(); sd = r.rolling(60).std().shift(1); z = r / sd
    sig = np.sign(r).where(z.abs() > 1.5, 0)
    for h in [1, 3]:
        fwd = r.rolling(h).sum().shift(-h)
        x = (sig * fwd)[sig != 0].dropna()
        for per, a, b in ([('1987-94', '1987', '1994'), ('1995-02', '1995', '2002')] if s == 'VUSTX' else [('2003-12', '2003', '2012'), ('2013-19', '2013', '2019'), ('2020-26', '2020', '2026')]):
            xx = x.loc[a:b]
            rows.append(dict(sym=s, h=h, period=per, n=len(xx), mean_bp=round(xx.mean() * 1e4, 1), t=round(xx.mean() / xx.std() * np.sqrt(len(xx)), 2), hit=round((xx > 0).mean(), 2)))
D = pd.DataFrame(rows); print(D.to_string())
open('m3_tlt_bigmove.md', 'w').write('# Long-Treasury big-move continuation (12 Dec 2026)\n\nPositive = continuation.\n\n' + D.to_markdown(index=False) + '\n')
