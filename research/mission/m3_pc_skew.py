"""Cboe equity put/call ratio (2006-2019, cdn.cboe.com) and Cboe SKEW index (1990-2026) as timing signals (12 Dec 2026, worker).
Rules fixed in advance: z = (5-day mean - 252-day mean) / 252-day sd at the close. Forward 5-day and 20-day SPY/QQQ returns,
non-overlapping samples for t. Contrarian idea: high put/call (fear) -> higher returns; SKEW high (tail fear) -> ?
Also MRD: next-day bounce on MRD signal days when P/C z > 1. Periods: P/C 2007-12 / 2013-19; SKEW 1992-2008 / 2009-26."""
import io, numpy as np, pandas as pd, yfinance as yf
pc = pd.read_csv('/tmp/claude-0/epc.csv', skiprows=2); pc.columns = [c.strip() for c in pc.columns]
pc['DATE'] = pd.to_datetime(pc.DATE.str.strip(), format='mixed'); pc = pc.set_index('DATE')['P/C Ratio'].astype(float)
sk = pd.read_csv('/tmp/claude-0/skew.csv', parse_dates=['DATE'], date_format='%m/%d/%Y').set_index('DATE').SKEW
px = yf.download(['SPY', 'QQQ'], start='1990-01-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
def z(s): s = s.reindex(px.index).ffill(limit=3); m = s.rolling(5).mean(); return (m - s.rolling(252, min_periods=200).mean()) / s.rolling(252, min_periods=200).std()
rows = []
for name, sig, pers in [('equity P/C', z(pc), [('2007-12', '2007', '2012'), ('2013-19', '2013', '2019-10')]),
                        ('SKEW', z(sk), [('1992-08', '1992', '2008'), ('2009-26', '2009', '2026')])]:
    for s in ['SPY', 'QQQ']:
        for h in (5, 20):
            f = px[s].shift(-h) / px[s] - 1
            for per, a, b in pers:
                x = pd.DataFrame({'z': sig, 'f': f}).loc[a:b].dropna().iloc[::h]
                if len(x) < 30: continue
                c = np.corrcoef(x.z, x.f)[0, 1]; t = c * np.sqrt((len(x) - 2) / (1 - c * c))
                rows.append(dict(signal=name, sym=s, h=h, per=per, n=len(x), corr=round(c, 3), t=round(t, 2),
                                 fwd_hi_pct=round(x[x.z > 1].f.mean() * 100, 2), fwd_rest_pct=round(x[x.z <= 1].f.mean() * 100, 2)))
print(pd.DataFrame(rows).to_markdown(index=False))
