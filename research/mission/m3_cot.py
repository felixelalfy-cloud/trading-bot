"""13 Dec 2026 (worker): does CFTC positioning (Traders in Financial Futures) predict returns? Signals per market, using
net position / open interest of leveraged funds (lev) and asset managers (am), z-scored over the trailing 156 weeks.
Report = Tuesday positions, public Friday 15:30 ET -> returns measured from the FRIDAY close of release week (no look-ahead).
Targets: ES->SPY, NQ->QQQ, TY->IEF, US/UB->TLT. Forward 1 week and 4 weeks (4w sampled every 4th week = non-overlapping).
Test: correlation of z with forward return and the t of the slope, per period 2009-15 / 2016-26 (first 3y used for z).
Pass idea: same sign and |t| >= 2 in both periods, then a simple rule (long if z < -1 / flat) vs buy & hold."""
import pandas as pd, numpy as np, yfinance as yf
D = pd.read_csv('cot_tff.csv', parse_dates=['report_date_as_yyyy_mm_dd'])
TGT = {'ES': 'SPY', 'NQ': 'QQQ', 'TY': 'IEF', 'US': 'TLT', 'UB': 'TLT'}
px = yf.download(sorted(set(TGT.values())), start='2006-01-01', auto_adjust=True, progress=False)['Close']
fri = px.resample('W-FRI').last()
rows = []
for mkt, etf in TGT.items():
    d = D[D.mkt == mkt].set_index('report_date_as_yyyy_mm_dd').sort_index()
    oi = d.open_interest_all.astype(float)
    sig = {'lev': (d.lev_money_positions_long.astype(float) - d.lev_money_positions_short.astype(float)) / oi,
           'am': (d.asset_mgr_positions_long.astype(float) - d.asset_mgr_positions_short.astype(float)) / oi}
    for name, s in sig.items():
        z = (s - s.rolling(156).mean()) / s.rolling(156).std()
        z.index = z.index + pd.Timedelta(days=3)            # Tuesday -> Friday release
        z = z.reindex(fri.index, method='ffill', limit=1)
        for h in [1, 4]:
            fwd = fri[etf].shift(-h) / fri[etf] - 1
            X = pd.concat([z, fwd], axis=1, keys=['z', 'f']).dropna()
            if h == 4: X = X.iloc[::4]
            for a, b in [('2009', '2015'), ('2016', '2026')]:
                x = X.loc[a:b]
                if len(x) < 50: continue
                c = x.z.corr(x.f); t = c * np.sqrt((len(x) - 2) / (1 - c * c))
                lo = x[x.z < -1].f.mean() * 1e4; hi = x[x.z > 1].f.mean() * 1e4; mid = x.f.mean() * 1e4
                rows.append(dict(mkt=mkt, etf=etf, who=name, h_w=h, period=f'{a}-{b}', n=len(x), corr=round(c, 3), t=round(t, 2),
                                 z_lt_m1_bp=round(lo, 1), all_bp=round(mid, 1), z_gt_1_bp=round(hi, 1)))
R = pd.DataFrame(rows); print(R.to_string())
open('m3_cot.md', 'w').write("# CFTC positioning (TFF) vs forward ETF returns (13 Dec 2026)\n\nz = net/OI z-score over 156 weeks, from the Friday release. "
  "4w rows are non-overlapping.\n\n" + R.to_markdown(index=False) + "\n")
