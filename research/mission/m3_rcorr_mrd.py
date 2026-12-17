"""Unseen-period check of the COR1M watch (17 Dec 2026, run H). COR1M starts 2006, so use a proxy that exists earlier:
21d average pairwise REALIZED correlation of the 9 sector SPDRs (1999+). MRD (live rule) on QQQ/XLK (+SMH from 2001):
regression of the MRD book's next-day return on entry days on hiVIX + hiRCORR (both vs trailing 252d median, HAC t).
1999-2006 = never used for this idea; 2007-26 = check that the proxy behaves like COR1M (m3_cboe_tilt.md: COR1M t +2.43/+1.96)."""
import sys, os, io, numpy as np, pandas as pd, yfinance as yf, requests
import statsmodels.api as sm
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
import core_shadow as cs
HERE = os.path.dirname(os.path.abspath(__file__))
sect = ['XLB', 'XLE', 'XLF', 'XLI', 'XLK', 'XLP', 'XLU', 'XLV', 'XLY']
px = yf.download(sect + ['QQQ', 'SMH'], start='1998-12-01', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']
rs = C[sect].pct_change()
def avg_corr(win):
    out = {}
    for i in range(21, len(rs)):
        m = rs.iloc[i - 20:i + 1].corr().values; n = m.shape[0]
        out[rs.index[i]] = (m.sum() - n) / (n * (n - 1))
    return pd.Series(out)
rc = avg_corr(21)
t = requests.get("https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv", timeout=30).text
d = pd.read_csv(io.StringIO(t)); d.columns = [c.upper() for c in d.columns]
vix = pd.Series(d['CLOSE'].values, index=pd.to_datetime(d['DATE'])).sort_index()
mrd = ['QQQ', 'SMH', 'XLK']
Cm, Hm, Lm = C[mrd], H[mrd], L[mrd]
w = cs.weights(Cm.assign(TLT=Cm.QQQ, IAU=Cm.QQQ), Hm.assign(TLT=Hm.QQQ, IAU=Hm.QQQ), Lm.assign(TLT=Lm.QQQ, IAU=Lm.QQQ), start='1999-12-01')[mrd].fillna(0)
R = Cm.pct_change().shift(-1)
def hi_of(f):
    m = f.rolling(252, min_periods=200).median(); return (f > m).where(m.notna()).reindex(w.index).ffill()
hv, hr = hi_of(vix), hi_of(rc)
# COR1M for the overlap check
t = requests.get("https://cdn.cboe.com/api/global/us_indices/daily_prices/COR1M_History.csv", timeout=30).text
d = pd.read_csv(io.StringIO(t)); d.columns = [c.upper() for c in d.columns]
cor = pd.Series(pd.to_numeric(d['CLOSE'], errors='coerce').values, index=pd.to_datetime(d['DATE'])).sort_index().dropna()
out = ['# Unseen check of the COR1M watch with realized sector correlation (17 Dec 2026, run H)\n',
       f'Agreement hiRCORR vs hiCOR1M (2007-26 days): {(hr.reindex(cor.index).dropna() == hi_of(cor).reindex(cor.index).dropna().reindex(hr.reindex(cor.index).dropna().index)).mean()*100:.0f}%\n',
       '| half | n days | b(hiRCORR) bp | t | b(hiVIX) bp | t |', '|---|---|---|---|---|---|']
for lo, hi in [('2000', '2006'), ('2007', '2016'), ('2017', '2026')]:
    act = (w.sum(axis=1) > 0) & hv.notna() & hr.notna()
    r = (w[act] * R[act].fillna(0)).sum(axis=1)
    D = pd.DataFrame({'r': r, 'hv': hv[act].astype(float), 'hr': hr[act].astype(float)}).loc[lo:hi + '-12-31'].dropna()
    m = sm.OLS(D.r, sm.add_constant(D[['hv', 'hr']])).fit(cov_type='HAC', cov_kwds={'maxlags': 5})
    out.append(f"| {lo}-{hi} | {len(D)} | {m.params['hr']*1e4:+.1f} | {m.tvalues['hr']:+.2f} | {m.params['hv']*1e4:+.1f} | {m.tvalues['hv']:+.2f} |")
open(os.path.join(HERE, 'm3_rcorr_mrd.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
