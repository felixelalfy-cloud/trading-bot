"""Treasury quarterly refunding announcement day (13 Dec 2026, worker).
Dates = TreasuryDirect announcementDate of the refunding 10y note (issue month Feb/May/Aug/Nov, not TIPS).
TLT/IEF/SPY close-to-close returns and FRED 10y/30y yield changes on days -1/0/+1 vs all other days.
Halves 2005-15 / 2016-26. Pass = same sign, |t| >= 2 in both halves."""
import json, numpy as np, pandas as pd, yfinance as yf
d = json.load(open('/tmp/claude-0/t10.json'))
ann = sorted({pd.Timestamp(x['announcementDate'][:10]) for x in d
              if x.get('tips') in (None, 'No') and pd.Timestamp(x['issueDate']).month in (2, 5, 8, 11)})
fomc = set(pd.to_datetime(pd.read_csv('fomc_dates.csv').iloc[:, 0]))
px = yf.download(['TLT', 'IEF', 'SPY'], start='2004-06-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
r = px.pct_change() * 1e4
y = pd.concat([pd.read_csv(f'fred_DGS{k}.csv', index_col=0, parse_dates=True).iloc[:, 0].rename(f'y{k}') for k in (10, 30)], axis=1)
y = y.apply(pd.to_numeric, errors='coerce').diff() * 100
data = r.join(y, how='left'); idx = data.index
pos = [idx.searchsorted(a) for a in ann if a >= idx[0]]
rows = []
for k in (-1, 0, 1):
    mark = pd.Series(False, index=idx)
    for p in pos:
        if 0 <= p + k < len(idx): mark.iloc[p + k] = True
    for col in data.columns:
        for per, a, b in [('2005-15', '2005', '2015'), ('2016-26', '2016', '2026')]:
            x = data[col].loc[a:b].dropna(); m = mark.reindex(x.index).fillna(False)
            a1, b1 = x[m], x[~m]
            t = (a1.mean() - b1.mean()) / np.sqrt(a1.var() / len(a1) + b1.var() / len(b1))
            rows.append(dict(day=k, series=col, period=per, n=len(a1), event=round(a1.mean(), 1), other=round(b1.mean(), 1), t=round(t, 2)))
o = pd.DataFrame(rows).to_markdown(index=False); print(o)
nf = sum(1 for a in ann if a in fomc)
txt = f'# Refunding announcement day (13 Dec 2026)\n\n{__doc__}\n\nEvents: {len(ann)} ({ann[0].date()}..{ann[-1].date()}), {nf} on an FOMC day. Returns in bp, yields in bp change.\n\n{o}\n'
open('m3_refunding_day.md', 'w').write(txt)
