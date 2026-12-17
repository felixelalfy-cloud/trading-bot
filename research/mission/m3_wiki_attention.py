"""Wikipedia attention as a fear gauge (17 Dec 2026, run H; NEW data: Wikimedia pageviews REST API, daily since Jul 2015,
needs a User-Agent). Pages: Recession, Stock market crash, Bear market, Stock market. Fear score = mean over pages of
z(log views) vs trailing 60 days (known at that day's end; views are UTC days -> use the score from the day BEFORE the trade day
close to be safe). Tests: (A) next 5d QQQ return when score in top 10% vs rest (non-overlapping blocks for t);
(B) MRD entries (live rule) next-day return when score high vs not (beyond VIX via regression). Halves 2016-20 / 2021-26."""
import os, sys, io, time, json, subprocess, numpy as np, pandas as pd, yfinance as yf, requests
import statsmodels.api as sm
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
import core_shadow as cs
HERE = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "FelixTradingResearch/1.0 (felixelalfy-cloud@users.noreply.github.com)"}
pages = ['Recession', 'Stock_market_crash', 'Bear_market', 'Stock_market']
cache = os.path.join(HERE, 'wiki_pageviews.csv')
if os.path.exists(cache):
    V = pd.read_csv(cache, index_col=0, parse_dates=True)
else:
    V = {}
    for p in pages:
        u = f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/{p}/daily/20150701/20261216"
        for k in range(3):
            r = requests.get(u, headers=UA, timeout=60)
            if r.status_code == 200: break
            time.sleep(30)
        it = r.json()['items']
        V[p] = pd.Series({pd.Timestamp(x['timestamp'][:8]): x['views'] for x in it})
        time.sleep(8)
    V = pd.DataFrame(V); V.to_csv(cache)
L = np.log(V.clip(lower=1))
Z = (L - L.rolling(60, min_periods=40).mean()) / L.rolling(60, min_periods=40).std()
score = Z.mean(axis=1).dropna()
px = yf.download(cs.MRD, start='2015-01-01', auto_adjust=True, progress=False)
C, H, Lw = px['Close'], px['High'], px['Low']
sc = score.shift(1).reindex(C.index, method='ffill')          # previous UTC day's views
q = C['QQQ']; f5 = q.shift(-5) / q - 1
thr = sc.rolling(500, min_periods=250).quantile(0.9)          # point-in-time top-decile threshold
hi = (sc > thr).where(thr.notna())
w = cs.weights(C.assign(TLT=C.QQQ, IAU=C.QQQ), H.assign(TLT=H.QQQ, IAU=H.QQQ), Lw.assign(TLT=Lw.QQQ, IAU=Lw.QQQ), start='2016-01-04')[cs.MRD]
R = C.pct_change().shift(-1)
t = requests.get("https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv", timeout=30).text
d = pd.read_csv(io.StringIO(t)); d.columns = [c.upper() for c in d.columns]
vix = pd.Series(d['CLOSE'].values, index=pd.to_datetime(d['DATE'])).sort_index()
vm = vix.rolling(252).median(); hv = (vix > vm).where(vm.notna()).reindex(C.index).ffill()
out = ['# Wikipedia fear attention (17 Dec 2026, run H)\n', f'Pages {pages}; score = mean z(log views, 60d); high = above trailing 500d 90th pct (prev UTC day).\n',
       '| half | A n hi/rest | A 5d hi % | A 5d rest % | A t | B n | B b(hi) bp | t | b(hiVIX) bp | t |', '|---|---|---|---|---|---|---|---|---|---|']
for lo, hy in [('2016', '2020'), ('2021', '2026')]:
    ix = q.loc[lo:hy].index[::5]
    D = pd.DataFrame({'f': f5.reindex(ix), 'h': hi.reindex(ix)}).dropna()
    a, b = D[D.h.astype(bool)].f, D[~D.h.astype(bool)].f
    tA = (a.mean() - b.mean()) / np.sqrt(a.var() / len(a) + b.var() / len(b)) if len(a) > 2 else np.nan
    act = (w.sum(axis=1) > 0) & hi.notna() & hv.notna()
    rr = (w[act] * R[cs.MRD][act]).sum(axis=1)
    B = pd.DataFrame({'r': rr, 'h': hi[act].astype(float), 'v': hv[act].astype(float)}).loc[lo:hy].dropna()
    m = sm.OLS(B.r, sm.add_constant(B[['v', 'h']])).fit(cov_type='HAC', cov_kwds={'maxlags': 5})
    out.append(f"| {lo}-{hy} | {len(a)}/{len(b)} | {a.mean()*100:+.2f} | {b.mean()*100:+.2f} | {tA:+.2f} | {len(B)} | {m.params['h']*1e4:+.1f} | {m.tvalues['h']:+.2f} | {m.params['v']*1e4:+.1f} | {m.tvalues['v']:+.2f} |")
out.append(f'\nToday score {score.iloc[-1]:+.2f} (threshold {thr.dropna().iloc[-1]:+.2f}).')
open(os.path.join(HERE, 'm3_wiki_attention.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
