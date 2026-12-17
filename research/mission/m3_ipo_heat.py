"""17 Dec 2026 (worker, run N): IPO market heat as sentiment (Baker-Wurgler use IPO counts / first-day returns). Monthly count of
operating-company IPOs >= $100M (ipo_priced.csv, SPACs removed as in m3_ipo_lockup) -> trailing 3-month count, z vs trailing 36 months.
Next 3-month and 12-month QQQ/SPY return regressed on it (non-overlapping 3-month steps for the 3m test). 2010-26 only (few cycles)."""
import os, numpy as np, pandas as pd, yfinance as yf
H = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(H, 'm3_ipo_lockup.py')).read().split("print('events', len(U))")[0]
g = {'__file__': os.path.join(H, 'm3_ipo_lockup.py')}; exec(src, g); U = g['U']
cnt = U.groupby(U.date.dt.to_period('M')).size().reindex(pd.period_range('2009-06', '2026-11', freq='M'), fill_value=0)
c3 = cnt.rolling(3).sum(); z = (c3 - c3.rolling(36, min_periods=24).mean()) / c3.rolling(36, min_periods=24).std()
z.index = z.index.to_timestamp('M')
px = yf.download(['SPY', 'QQQ'], start='2009-01-01', end='2026-12-17', auto_adjust=True, progress=False)['Close'].resample('ME').last()
rows = []
for asset in ['SPY', 'QQQ']:
    for h, step in [(3, 3), (12, 12)]:
        f = px[asset].shift(-h) / px[asset] - 1
        j = pd.concat([z, f], axis=1).dropna().iloc[::step]; x, y = j.iloc[:, 0], j.iloc[:, 1]
        b = np.polyfit(x, y, 1); e = y - np.polyval(b, x); se = np.sqrt(e.var() / ((x - x.mean()) ** 2).sum())
        hot = y[x > 1].mean(); cold = y[x < -1].mean()
        rows.append(dict(asset=asset, horizon_m=h, n=len(j), slope_pct_per_sd=round(b[0] * 100, 2), t=round(b[0] / se, 2), hot_z_gt1=round(hot * 100, 1), cold_z_lt_m1=round(cold * 100, 1)))
T = pd.DataFrame(rows); print(T.to_string())
open(os.path.join(H, 'm3_ipo_heat.md'), 'w').write('# IPO market heat -> future index returns (17 Dec 2026, run N)\n\n' + __doc__ + '\n\n' + T.to_markdown(index=False) + '\n')
