"""Credit spread (Moody's BAA minus 10y Treasury, FRED BAA10Y, daily 1986+) as a signal (17 Dec 2026, run H; not tested before).
Note: FRED value for day t is published next morning -> use it from the close of t+1 (shift 1).
(A) Index timing: hold SPY (1987-2026) / QQQ (2000-2026) when the spread is below its 63d high-water mark... fixed rule:
    OUT when the spread rose > 30 bp over the last 21 days (credit stress widening), else IN. Daily, cost 0.03%/side.
(B) MRD entries: next-day return when spread widening (21d change > 0) vs not, beyond hiVIX (HAC).
Halves: SPY 1987-2006 / 2007-26 (first half never used for MRD/credit here), QQQ 2000-12 / 2013-26 (MRD from 2000)."""
import os, io, sys, subprocess, numpy as np, pandas as pd, yfinance as yf, requests
import statsmodels.api as sm
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
import core_shadow as cs
HERE = os.path.dirname(os.path.abspath(__file__))
t = subprocess.run(['curl', '-sL', 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=BAA10Y'], capture_output=True, text=True).stdout
sp = pd.read_csv(io.StringIO(t), index_col=0, parse_dates=True).iloc[:, 0].apply(pd.to_numeric, errors='coerce').dropna()
t = requests.get("https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv", timeout=30).text
d = pd.read_csv(io.StringIO(t)); d.columns = [c.upper() for c in d.columns]
vix = pd.Series(d['CLOSE'].values, index=pd.to_datetime(d['DATE'])).sort_index()
px = yf.download(['SPY', 'QQQ', 'XLK', 'SMH'], start='1986-01-01', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']
s = sp.reindex(C.index).ffill().shift(1)               # known at the close of the next trading day
ch21 = s - s.shift(21)
def st(r):
    eq = (1 + r).cumprod(); return r.mean() / r.std() * np.sqrt(252), eq.iloc[-1] ** (252 / len(r)) - 1, (eq / eq.cummax() - 1).min()
out = ['# Credit spread (BAA-10y) as timing and MRD filter (17 Dec 2026, run H)\n', 'A: OUT of the index when the spread rose > 30 bp over 21 days. Sharpe / CAGR / maxDD. B: MRD next-day book return on entry days, spread widening (21d change > 0), HAC with hiVIX control.\n',
       '| index | half | B&H | credit rule | % in |', '|---|---|---|---|---|']
for sym, halves in [('SPY', [('1994', '2006'), ('2007', '2026')]), ('QQQ', [('2000', '2012'), ('2013', '2026')])]:
    r = C[sym].pct_change()
    pos = (ch21 <= 0.30).astype(float).shift(1).fillna(1)      # decided at the close, held next day
    strat = pos * r - pos.diff().abs().fillna(0) * 0.0003
    for lo, hi in halves:
        a, b = st(r.loc[lo:hi].dropna()), st(strat.loc[lo:hi].dropna())
        out.append(f'| {sym} | {lo}-{hi} | {a[0]:.2f} / {a[1]*100:.1f}% / {a[2]*100:.0f}% | {b[0]:.2f} / {b[1]*100:.1f}% / {b[2]*100:.0f}% | {pos.loc[lo:hi].mean()*100:.0f} |')
mrd = ['QQQ', 'XLK', 'SMH']
Cm, Hm, Lm = C[mrd], H[mrd], L[mrd]
w = cs.weights(Cm.assign(TLT=Cm.QQQ, IAU=Cm.QQQ), Hm.assign(TLT=Hm.QQQ, IAU=Hm.QQQ), Lm.assign(TLT=Lm.QQQ, IAU=Lm.QQQ), start='2000-01-03')[mrd].fillna(0)
R = Cm.pct_change().shift(-1)
v = vix.reindex(C.index).ffill(); hv = (v > v.rolling(252, min_periods=200).median()).astype(float)
wid = (ch21 > 0).astype(float)
out += ['\n| MRD half | n | b(widening) bp | t | b(hiVIX) bp | t |', '|---|---|---|---|---|---|']
for lo, hi in [('2000', '2012'), ('2013', '2026')]:
    act = (w.sum(axis=1) > 0) & ch21.notna()
    D = pd.DataFrame({'r': (w[act] * R[act].fillna(0)).sum(axis=1), 'w': wid[act], 'v': hv[act]}).loc[lo:hi].dropna()
    m = sm.OLS(D.r, sm.add_constant(D[['w', 'v']])).fit(cov_type='HAC', cov_kwds={'maxlags': 5})
    out.append(f"| {lo}-{hi} | {len(D)} | {m.params['w']*1e4:+.1f} | {m.tvalues['w']:+.2f} | {m.params['v']*1e4:+.1f} | {m.tvalues['v']:+.2f} |")
out.append(f'\nNow: BAA-10y {sp.iloc[-1]:.2f}%, 21d change {ch21.dropna().iloc[-1]*100:+.0f} bp')
open(os.path.join(HERE, 'm3_credit_spread.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
