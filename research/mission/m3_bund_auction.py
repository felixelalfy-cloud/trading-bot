"""12 Dec 2026 (worker): pre-auction supply effect in German Bunds (a second market, and EUR-listed for IBKR).
Dates: Finanzagentur auction history since 1999 (bund_auctions_1999.csv, from emissionshistorie_en.xlsx; auctions incl. taps).
ETF: EXHE.DE (iShares eb.rexx Government Germany 10.5+), DBXG.DE cross-check. Fixed window as the US sleeve: return days -4..0.
Groups: long (15/20/30Y Bund auctions), 10Y Bund. 'other' = days in no long/10Y window."""
import pandas as pd, numpy as np, yfinance as yf
B = pd.read_csv('bund_auctions_1999.csv', parse_dates=['date'])
long_ = B[(B.type == 'Bund') & B.seg.isin(['15 Y', '20 Y', '30 Y'])].date.unique()
ten = B[(B.type == 'Bund') & (B.seg == '10 Y')].date.unique()
A30 = pd.to_datetime(pd.read_csv('auction_dates_30y.csv').date)
px = yf.download(['EXHE.DE', 'DBXG.DE'], start='2008-01-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
r = px.pct_change().where(px.diff() != 0)    # drop stale (unchanged) quotes
idx = r.index
def mask(dates):
    w = pd.Series(False, index=idx)
    for a in pd.to_datetime(dates):
        i = idx.searchsorted(a)
        if i < len(idx) and idx[i] == a: w.iloc[max(0, i - 4):i + 1] = True
    return w
mL, m10, mUS = mask(long_), mask(ten), mask(A30)
rows = []
for s in r:
    for nm, m in [('long 15-30Y', mL), ('10Y', m10), ('long not in 10Y window', mL & ~m10), ('US 30y window', mUS)]:
        for per, a, b in [('2008-15', '2008', '2015'), ('2016-26', '2016', '2026')]:
            rr = r[s].loc[a:b]; M = m.loc[a:b]; O = ~(mL | m10 | mUS).loc[a:b]
            x, o = rr[M].dropna(), rr[O].dropna()
            t = (x.mean() - o.mean()) / np.sqrt(x.var() / len(x) + o.var() / len(o))
            rows.append(dict(etf=s, window=nm, per=per, n=len(x), bp=round(x.mean() * 1e4, 1), other_bp=round(o.mean() * 1e4, 1), diff_t=round(t, 2)))
R = pd.DataFrame(rows); print(R.to_string())
open('m3_bund_auction.md', 'w').write('# Pre-auction window in German Bund ETFs (12 Dec 2026)\n\n' + R.to_markdown(index=False) + f'\n\nlong auctions {len(long_)}, 10Y {len(ten)} since 1999\n')
