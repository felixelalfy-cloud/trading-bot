"""17 Dec 2026 (worker, run N): aggregate earnings surprise as a market timer (Kothari-Lewellen-Warner 2006: aggregate earnings news
predicts market returns NEGATIVELY / no positive drift). NEW data: Nasdaq earnings history (>= 5 estimates). Monthly: median surprise %
and share of beats over releases in the trailing 63 calendar days, at month-end -> next-month SPY / QQQ return. OLS slope t,
plus a tercile split (thresholds from the trailing 36 months only). Periods 2011-18 / 2019-26."""
import glob, warnings, numpy as np, pandas as pd, yfinance as yf
warnings.filterwarnings('ignore')
E = pd.concat([pd.read_csv(f) for f in sorted(glob.glob('/tmp/claude-0/earn/*.csv'))])
E['spv'] = pd.to_numeric(E.sp, errors='coerce'); E['nv'] = pd.to_numeric(E.n, errors='coerce'); E['d'] = pd.to_datetime(E.date)
E = E[(E.nv >= 5) & E.spv.notna()]; E['spw'] = E.spv.clip(-50, 50)
days = pd.date_range('2010-04-01', '2026-12-16')
g = E.groupby('d').agg(s=('spw', 'sum'), b=('spv', lambda x: (x > 0).sum()), n=('spv', 'size')).reindex(days, fill_value=0)
r63 = g.rolling(63).sum(); mean63 = r63.s / r63.n; beat63 = r63.b / r63.n
sig = pd.DataFrame(dict(mean=mean63, beat=beat63)).resample('ME').last()
px = yf.download(['SPY', 'QQQ'], start='2010-01-01', end='2026-12-17', auto_adjust=True, progress=False)['Close'].resample('ME').last()
nxt = px.pct_change().shift(-1)
rows = []
for per, a, b in [('2011-18', '2011', '2018'), ('2019-26', '2019', '2026')]:
    for k in ['mean', 'beat']:
        for asset in ['SPY', 'QQQ']:
            j = pd.concat([sig[k], nxt[asset]], axis=1).loc[a:b].dropna(); x, y = j.iloc[:, 0], j.iloc[:, 1]
            z = (x - x.mean()) / x.std(); bb = np.polyfit(z, y, 1); e = y - np.polyval(bb, z); se = np.sqrt(e.var() / ((z - z.mean()) ** 2).sum())
            lo = sig[k].rolling(36, min_periods=24).quantile(1 / 3).loc[a:b]; hi = sig[k].rolling(36, min_periods=24).quantile(2 / 3).loc[a:b]
            jj = j.assign(lo=lo, hi=hi).dropna()
            rows.append(dict(period=per, signal=k, asset=asset, months=len(j), slope_pct_per_sd=round(bb[0] * 100, 2), t=round(bb[0] / se, 2),
                             low_tercile_next=round(jj[jj.iloc[:, 0] <= jj.lo].iloc[:, 1].mean() * 100, 2), high_tercile_next=round(jj[jj.iloc[:, 0] >= jj.hi].iloc[:, 1].mean() * 100, 2)))
T = pd.DataFrame(rows); print(T.to_string())
open('m3_agg_surprise.md', 'w').write('# Aggregate earnings surprise -> next-month market (17 Dec 2026, run N)\n\n' + __doc__ + '\n\n' + T.to_markdown(index=False) + '\n')
