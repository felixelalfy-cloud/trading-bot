"""Aggregate insider buying as a market-timing signal (Seyhun 1988, Lakonishok-Lee 2001) (12 Dec 2026, worker).
Signal at each month end: number of distinct (issuer, insider) open-market PURCHASES filed in the month by officers/directors
(SEC Form 4 code P, price >= 2), as a z-score vs the trailing 24 months. Forward 1/3/6-month SPY and IWM returns
(month-end closes, overlapping windows -> Newey-West-ish t via non-overlapping check). 2006-15 vs 2016-26.
Pass = same sign and t >= 2 in both periods for the 3-month horizon, then a timing sleeve check."""
import numpy as np, pandas as pd, yfinance as yf
d = pd.read_csv('/tmp/claude-0/insider_buys.csv.gz', dtype=str)
d['fd'] = pd.to_datetime(d.FILING_DATE, errors='coerce'); d['p'] = pd.to_numeric(d.TRANS_PRICEPERSHARE, errors='coerce')
d = d[d.RPTOWNER_RELATIONSHIP.fillna('').str.contains('Officer|Director') & (d.p >= 2)]
cnt = d.drop_duplicates(['ISSUERCIK', 'RPTOWNERCIK', 'fd']).groupby(d.fd.dt.to_period('M')).size()
cnt = cnt[cnt.index <= pd.Period('2026-03')]
z = (cnt - cnt.rolling(24).mean()) / cnt.rolling(24).std()
px = yf.download(['SPY', 'IWM'], start='2005-12-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
m = px.resample('ME').last(); m.index = m.index.to_period('M')
rows = []
for s in ['SPY', 'IWM']:
    for h in (1, 3, 6):
        fwd = m[s].shift(-h) / m[s] - 1
        x = pd.DataFrame({'z': z, 'f': fwd}).dropna()
        for per, a, b in [('2008-15', '2008-01', '2015-12'), ('2016-26', '2016-01', '2026-03')]:
            y = x.loc[pd.Period(a):pd.Period(b)]
            yy = y.iloc[::h]                                    # non-overlapping for the t-stat
            beta = np.polyfit(yy.z, yy.f, 1)[0]; c = np.corrcoef(yy.z, yy.f)[0, 1]; t = c * np.sqrt((len(yy) - 2) / (1 - c * c))
            hi, lo = y[y.z > 1].f.mean(), y[y.z <= 1].f.mean()
            rows.append(dict(sym=s, h_m=h, per=per, n=len(yy), corr=round(c, 2), t=round(t, 2), fwd_if_z_gt_1_pct=round(hi * 100, 2), fwd_else_pct=round(lo * 100, 2), months_z_gt_1=int((y.z > 1).sum())))
print(pd.DataFrame(rows).to_markdown(index=False))
print('\nTop months by z:'); print(z.dropna().sort_values().tail(8).round(2).to_markdown())
