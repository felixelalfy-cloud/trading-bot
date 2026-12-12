"""M7: option D for a EUR investor. UCITS twins move like the US ETFs converted to EUR (unhedged). Re-run option D with all
prices in EUR (USD price / EURUSD), momentum also in EUR, money market = EUR cash at 0% (conservative) vs SHY in EUR.
Compare with Nasdaq buy & hold in EUR. 1,000 EUR account, 1.40 EUR/ticket, 0.05% spread."""
import numpy as np, pandas as pd, yfinance as yf, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
import optd_shadow as o
from lib import stats
px = yf.download(['QQQ', 'TLT', 'GLD', 'SHY', 'EURUSD=X'], start='2003-12-01', auto_adjust=True, progress=False)['Close'].ffill().dropna()
fx = px['EURUSD=X']
eur = px[['QQQ', 'TLT', 'GLD', 'SHY']].div(fx, axis=0)
eur0 = eur.copy(); eur0['SHY'] = 100.0                       # EUR cash at 0%
rows = []
for nm, P in [('USD view (US investor)', px[['QQQ', 'TLT', 'GLD', 'SHY']]), ('EUR view, money market = SHY in EUR', eur), ('EUR view, money market = 0% EUR cash', eur0)]:
    r, W, q = o.run(P, '2005-01-01')
    for per, a, b in [('2005-15', '2005', '2015'), ('2016-26', '2016', '2026')]:
        s = stats(r.loc[a:b]); sq = stats(q.loc[a:b])
        rows.append(dict(view=nm, period=per, D_cagr=s['cagr'], D_sharpe=s['sharpe'], D_dd=s['maxdd'], nasdaq_cagr=sq['cagr'], nasdaq_sharpe=sq['sharpe'], nasdaq_dd=sq['maxdd']))
md = ["# Option D in EUR terms (unhedged UCITS twins), 1,000 EUR account\n", pd.DataFrame(rows).to_markdown(index=False),
      "\nEUR cash 0% is conservative (EUR money market paid ~0-4% depending on the year)."]
open('m7_eur.md', 'w').write("\n".join(md)); print("\n".join(md))
