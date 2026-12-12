"""13 Dec 2026 (worker): CFTC legacy COT (futures only, Socrata 6dca-aqww) for gold/silver/crude/copper: do speculator (non-commercial)
or hedger (commercial) net/OI extremes predict GLD/SLV/USO/CPER? Same method as m3_cot.py (156w z, from Friday release,
1w and non-overlapping 4w, 2009-15 / 2016-26)."""
import requests, pandas as pd, numpy as np, yfinance as yf
CODES = {'GC': ('088691', 'GLD'), 'SI': ('084691', 'SLV'), 'CL': ('067651', 'USO'), 'HG': ('085692', 'CPER')}
px = yf.download([v[1] for v in CODES.values()], start='2005-01-01', auto_adjust=True, progress=False)['Close']
fri = px.resample('W-FRI').last(); rows = []
for k, (code, etf) in CODES.items():
    d = pd.DataFrame(requests.get('https://publicreporting.cftc.gov/resource/6dca-aqww.json', params={'cftc_contract_market_code': code, '$limit': 5000,
          '$order': 'report_date_as_yyyy_mm_dd'}, timeout=60).json())
    if not len(d): print(k, 'no data'); continue
    d.index = pd.to_datetime(d.report_date_as_yyyy_mm_dd); d = d[~d.index.duplicated()]
    oi = d.open_interest_all.astype(float)
    sig = {'spec': (d.noncomm_positions_long_all.astype(float) - d.noncomm_positions_short_all.astype(float)) / oi,
           'comm': (d.comm_positions_long_all.astype(float) - d.comm_positions_short_all.astype(float)) / oi}
    for name, s in sig.items():
        z = (s - s.rolling(156).mean()) / s.rolling(156).std(); z.index = z.index + pd.Timedelta(days=3)
        z = z.reindex(fri.index, method='ffill', limit=1)
        for h in [1, 4]:
            fwd = fri[etf].shift(-h) / fri[etf] - 1
            X = pd.concat([z, fwd], axis=1, keys=['z', 'f']).dropna()
            if h == 4: X = X.iloc[::4]
            for a, b in [('2009', '2015'), ('2016', '2026')]:
                x = X.loc[a:b]
                if len(x) < 50: continue
                c = x.z.corr(x.f); t = c * np.sqrt((len(x) - 2) / (1 - c * c))
                rows.append(dict(mkt=k, etf=etf, who=name, h_w=h, period=f'{a}-{b}', n=len(x), corr=round(c, 3), t=round(t, 2),
                                 z_lt_m1_bp=round(x[x.z < -1].f.mean() * 1e4, 1), all_bp=round(x.f.mean() * 1e4, 1), z_gt_1_bp=round(x[x.z > 1].f.mean() * 1e4, 1)))
R = pd.DataFrame(rows); print(R.to_string())
open('m3_cot_commod.md', 'w').write("# CFTC legacy COT (commodities) vs forward ETF returns (13 Dec 2026)\n\n" + R.to_markdown(index=False) + "\n")
