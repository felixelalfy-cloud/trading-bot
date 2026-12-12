"""12 Dec 2026 (worker): 'Sell in May' / Halloween switch for a low-turnover IBKR account (2 switches/yr). Fixed in advance:
hold stocks Nov-Apr, long Treasuries May-Oct (switch at the last close of Apr/Oct). Compare with stocks buy & hold.
SPY + VUSTX from 1993 (unseen for everything we did), QQQ + VUSTX from 2000. Cost 0.14%/order (IBKR 1k) -> 4 orders/yr."""
import pandas as pd, numpy as np, yfinance as yf
from lib import stats, alpha
px = yf.download(['SPY', 'QQQ', 'VUSTX'], start='1993-01-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
r = px.pct_change()
m = r.index.month; summer = pd.Series((m >= 5) & (m <= 10), index=r.index)
sw = summer.astype(int).diff().abs().fillna(0)
rows = []
for eq in ['SPY', 'QQQ']:
    strat = np.where(summer, r['VUSTX'], r[eq]) - sw * 2 * 0.0014
    strat = pd.Series(strat, index=r.index)
    for per, a, b in [('1993-2005', '1993', '2005'), ('2006-15', '2006', '2015'), ('2016-26', '2016', '2026')]:
        s = strat.loc[a:b].dropna(); q = r[eq].loc[s.index]
        if len(s) < 500: continue
        rows.append(dict(equity=eq, period=per, **{f'sw_{k}': v for k, v in stats(s).items()}, **{f'bh_{k}': v for k, v in stats(q).items()}, **alpha(s, q)))
        # summer vs winter equity returns
D = pd.DataFrame(rows); print(D.to_string())
st = pd.DataFrame({eq: [r[eq][summer].mean() * 252 * 100, r[eq][~summer].mean() * 252 * 100] for eq in ['SPY', 'QQQ', 'VUSTX']}, index=['May-Oct ann%', 'Nov-Apr ann%']).round(1)
print(st)
open('m3_halloween.md', 'w').write('# Halloween switch (stocks Nov-Apr, long Treasuries May-Oct) (12 Dec 2026)\n\n' + D.to_markdown(index=False) + '\n\n' + st.to_markdown() + '\n')
