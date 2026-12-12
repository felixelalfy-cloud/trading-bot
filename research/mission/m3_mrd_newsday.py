"""MRD dips on scheduled macro-news days vs other dips (12 Dec 2026, worker). Uses exact CPI/jobs dates (macro_release_dates.csv)
and FOMC decision days (fomc_dates.csv). MRD entry rule as live (IBS < 0.3 or RSI2 < 20 with close > SMA200), QQQ/SMH/XLK,
next-day close-to-close return after the signal close. Question: do news-day dips revert more or less? A filter only if the
difference holds in both 2005-15 and 2016-26 with t >= 2."""
import numpy as np, pandas as pd, yfinance as yf
m = pd.read_csv('macro_release_dates.csv', parse_dates=['release_date']); f = pd.to_datetime(pd.read_csv('fomc_dates.csv').date)
P = yf.download(['QQQ', 'SMH', 'XLK'], start='2004-01-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L = P['Close'], P['High'], P['Low']; idx = C.index
def tday(d): i = idx.searchsorted(d); return idx[i] if i < len(idx) else None
news = set(tday(d) for d in list(m.release_date) + list(f)) - {None}
def rsi2(c):
    d = c.diff(); up = d.clip(lower=0).ewm(alpha=0.5).mean(); dn = (-d.clip(upper=0)).ewm(alpha=0.5).mean(); return 100 - 100 / (1 + up / dn)
rows = []
for s in ['QQQ', 'SMH', 'XLK']:
    c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]); sig = (ibs < 0.3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))
    nxt = c.shift(-1) / c - 1
    d = pd.DataFrame({'sig': sig, 'nxt': nxt, 'news': idx.isin(list(news))}, index=idx).dropna()
    d = d[d.sig]
    for per, a, b in [('2005-15', '2005', '2015'), ('2016-26', '2016', '2026')]:
        x = d.loc[a:b]; i, o = x[x.news].nxt, x[~x.news].nxt
        rows.append(dict(sym=s, per=per, news_n=len(i), news_bp=round(i.mean() * 1e4, 1), other_n=len(o), other_bp=round(o.mean() * 1e4, 1),
                         diff_t=round((i.mean() - o.mean()) / np.sqrt(i.var() / len(i) + o.var() / len(o)), 2)))
print(pd.DataFrame(rows).to_markdown(index=False))
