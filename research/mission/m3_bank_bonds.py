"""17 Dec 2026 (worker, run N): do US commercial banks' Treasury/agency purchases (Fed H.8 weekly, FRED TASACBW027SBOG, level in $bn,
week ending Wednesday, published the following Friday ~16:15) predict long Treasuries? Signal at the close of the Monday after
publication (safe lag): 4-week and 13-week % change of holdings. Next-week (5 trading days) and next-month TLT return; OLS t.
Also a switch: hold TLT only when the 13-week change > 0. Periods 2004-14 / 2015-26. Note: H.8 is revised; FRED has the latest
vintage, not real-time -> a pass would need ALFRED vintages."""
import numpy as np, pandas as pd, yfinance as yf
from lib import stats
h = pd.read_csv('fred_TASACBW027SBOG.csv', parse_dates=['observation_date']).set_index('observation_date').iloc[:, 0].astype(float)
px = yf.download(['TLT'], start='2003-01-01', end='2026-12-17', auto_adjust=True, progress=False)['Close'].squeeze()
known = h.copy(); known.index = known.index + pd.Timedelta(days=5)   # Wed + 5 = Monday after the Friday release
sig = pd.DataFrame({'c4': known.pct_change(4), 'c13': known.pct_change(13)})
sig = sig.reindex(px.index, method='ffill')
f5 = px.shift(-5) / px - 1; f21 = px.shift(-21) / px - 1
rows = []
for per, a, b in [('2004-14', '2004', '2014'), ('2015-26', '2015', '2026')]:
    for k in ['c4', 'c13']:
        for lab, y in [('next 5d', f5), ('next 21d', f21)]:
            j = pd.concat([sig[k], y], axis=1).loc[a:b].dropna()
            j = j.iloc[::5] if lab == 'next 5d' else j.iloc[::21]          # non-overlapping
            x, yy = (j.iloc[:, 0] - j.iloc[:, 0].mean()) / j.iloc[:, 0].std(), j.iloc[:, 1]
            bb = np.polyfit(x, yy, 1); e = yy - np.polyval(bb, x); se = np.sqrt(e.var() / ((x - x.mean()) ** 2).sum())
            rows.append(dict(period=per, signal=k, horizon=lab, n=len(j), slope_bp_per_sd=round(bb[0] * 1e4, 1), t=round(bb[0] / se, 2)))
    r = px.pct_change().shift(-1)
    sw = r.where(sig.c13 > 0, 0).loc[a:b]; bh = r.loc[a:b]
    rows.append(dict(period=per, signal='switch c13>0', horizon='daily', n=len(sw), slope_bp_per_sd=None, t=None, switch_sharpe=stats(sw)['sharpe'], tlt_sharpe=stats(bh)['sharpe']))
T = pd.DataFrame(rows); print(T.to_string())
open('m3_bank_bonds.md', 'w').write('# Bank Treasury purchases (H.8) -> TLT (17 Dec 2026, run N)\n\n' + __doc__ + '\n\n' + T.to_markdown(index=False) + '\n')
