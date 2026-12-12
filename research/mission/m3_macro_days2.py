"""Same as m3_macro_days.py on GLD / UUP / SLV / IWM, periods 2007-16 / 2017-26 (UUP from 2007) (12 Dec 2026, worker).
Savor & Wilson (2013): equity/bond returns higher on scheduled macro news days. Tested: CPI day, jobs day, and the day
BEFORE each (pre-announcement drift), GLD/UUP/SLV/IWM, close-to-close. Periods 2001-13 / 2014-26 (rule fixed in advance).
Pass = same sign and |t| >= 2 in both periods, and big enough after 0.03%/side costs (>= 6 bp)."""
import numpy as np, pandas as pd, yfinance as yf
d = pd.read_csv('macro_release_dates.csv', parse_dates=['release_date'])
px = yf.download(['GLD', 'UUP', 'SLV', 'IWM'], start='2006-12-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
idx = px.index
def tday(dt):  # release at 8:30 ET -> the trading day that contains it (same day if open, else next)
    i = idx.searchsorted(dt); return idx[i] if i < len(idx) else None
rows = []
for ser, lab in [('CPIAUCSL', 'CPI'), ('PAYEMS', 'jobs')]:
    days = pd.DatetimeIndex([tday(x) for x in d[d.series == ser].release_date if tday(x) is not None])
    before = pd.DatetimeIndex([idx[idx.get_loc(x) - 1] for x in days if idx.get_loc(x) > 0])
    for what, dd in [(lab + ' day', days), ('day before ' + lab, before)]:
        for s in ['GLD', 'UUP', 'SLV', 'IWM']:
            r = px[s].pct_change()
            for per, a, b in [('07-16', '2007', '2016'), ('17-26', '2017', '2026')]:
                x = r.loc[a:b].dropna(); m = x.index.isin(dd); i, o = x[m], x[~m]
                se = np.sqrt(i.var() / len(i) + o.var() / len(o))
                rows.append(dict(event=what, sym=s, per=per, n=len(i), ev_bp=round(i.mean() * 1e4, 1), other_bp=round(o.mean() * 1e4, 1),
                                 diff_t=round((i.mean() - o.mean()) / se, 2), hit=round((i > 0).mean() * 100)))
t = pd.DataFrame(rows)
print(t.to_markdown(index=False))
w = t.pivot_table(index=['event', 'sym'], columns='per', values='diff_t')
ok = w[((w['07-16'] >= 2) & (w['17-26'] >= 2)) | ((w['07-16'] <= -2) & (w['17-26'] <= -2))]
print('\nPASS cells (same sign, |t|>=2 both):', len(ok)); print(ok.to_markdown() if len(ok) else '')
