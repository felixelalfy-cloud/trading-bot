"""Follow-up to m3_cboe_new.md (17 Dec 2026, run H): is the implied-correlation / VVIX split just 'high VIX' again?
Day-level test (no pooling of the 3 correlated ETFs): MRD book return per day (live weights, cost 0.03%/side on weight changes).
1) Regression of the MRD book's next-day return on entry days: r = a + b1*hiVIX + b2*hiX (HAC t, 5 lags).
2) Practical tilt that keeps the average size: weight x1.5 when hiX, x0.5 when not (scaled so mean multiplier = 1 on MRD days).
   Compare Sharpe / CAGR / maxDD per half vs the live MRD book. Pass = Sharpe up in both halves AND b2 t >= 2 in both."""
import sys, os, io, numpy as np, pandas as pd, yfinance as yf, requests
import statsmodels.api as sm
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
import core_shadow as cs
HERE = os.path.dirname(os.path.abspath(__file__))

def cboe(n):
    t = requests.get(f"https://cdn.cboe.com/api/global/us_indices/daily_prices/{n}_History.csv", timeout=30).text
    d = pd.read_csv(io.StringIO(t)); d.columns = [c.upper() for c in d.columns]
    col = 'CLOSE' if 'CLOSE' in d.columns else d.columns[-1]
    return pd.Series(pd.to_numeric(d[col], errors='coerce').values, index=pd.to_datetime(d['DATE'])).sort_index().dropna()

px = yf.download(cs.MRD, start='2005-01-01', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']
w = cs.weights(C.assign(TLT=C.QQQ, IAU=C.QQQ), H.assign(TLT=H.QQQ, IAU=H.QQQ), L.assign(TLT=L.QQQ, IAU=L.QQQ), start='2006-03-01')[cs.MRD]
R = C.pct_change().shift(-1).reindex(w.index)

def hi_of(f):
    m = f.rolling(252, min_periods=200).median()
    return (f > m).where(m.notna()).reindex(C.index).ffill().reindex(w.index)

vix = cboe('VIX'); hv = hi_of(vix)
X = {'COR1M': hi_of(cboe('COR1M')), 'COR3M': hi_of(cboe('COR3M')), 'VVIX': hi_of(cboe('VVIX')), 'VIX (control)': hv}

def book(mult):
    ww = w.mul(mult, axis=0)
    r = (ww * R).sum(axis=1) - ww.diff().abs().sum(axis=1) * cs.COST
    return r.dropna()

def stats(r):
    eq = (1 + r).cumprod(); yrs = len(r) / 252
    return dict(cagr=eq.iloc[-1] ** (1 / yrs) - 1, sh=r.mean() / r.std() * np.sqrt(252), dd=(eq / eq.cummax() - 1).min())

halves = [('2007', '2016'), ('2017', '2026')]
out = ['# MRD tilt by implied correlation / VVIX, controlled for VIX (17 Dec 2026, run H)\n',
       'MRD book (QQQ/SMH/XLK live rule). hiX = feature above trailing 252d median. Regression on MRD-active days: next-day book return ~ hiVIX + hiX (HAC t).',
       'Tilt: multiplier 1.5 if hiX else 0.5, rescaled to mean 1 on active days (same average exposure).\n',
       '| feature | half | b(hiX) bp | t | b(hiVIX) bp | t | live Sharpe | tilt Sharpe | live CAGR | tilt CAGR | live DD | tilt DD |', '|---|---|---|---|---|---|---|---|---|---|---|---|']
base = book(pd.Series(1.0, index=w.index))
res = {}
for name, hx in X.items():
    for lo, hi in halves:
        sl = slice(lo, hi + '-12-31')
        act = (w.sum(axis=1) > 0) & hx.notna() & hv.notna()
        d = pd.DataFrame({'r': (w.loc[act] * R.loc[act]).sum(axis=1), 'hv': hv[act].astype(float), 'hx': hx[act].astype(float)}).loc[sl].dropna()
        cols = ['hv', 'hx'] if name != 'VIX (control)' else ['hv']
        m = sm.OLS(d.r, sm.add_constant(d[cols])).fit(cov_type='HAC', cov_kwds={'maxlags': 5})
        mult = pd.Series(np.where(hx.fillna(False).astype(bool), 1.5, 0.5), index=w.index)
        mult = mult / mult[act].loc[sl].mean() if act.loc[sl].any() else mult
        tb = book(mult).loc[sl]; bb = base.loc[sl]
        s0, s1 = stats(bb), stats(tb)
        bx = m.params.get('hx', np.nan); tx = m.tvalues.get('hx', np.nan)
        out.append(f"| {name} | {lo}-{hi} | {bx*1e4:+.1f} | {tx:+.2f} | {m.params['hv']*1e4:+.1f} | {m.tvalues['hv']:+.2f} | {s0['sh']:.2f} | {s1['sh']:.2f} | {s0['cagr']*100:.1f}% | {s1['cagr']*100:.1f}% | {s0['dd']*100:.0f}% | {s1['dd']*100:.0f}% |")
        res.setdefault(name, []).append((tx, s1['sh'] - s0['sh']))
out.append('\nVerdict:')
for name, v in res.items():
    if name == 'VIX (control)': continue
    ok = all(t >= 2 and ds > 0 for t, ds in v)
    out.append(f"- {name}: {'PASS' if ok else 'FAIL'} (t beyond VIX {v[0][0]:+.2f}/{v[1][0]:+.2f}, Sharpe change {v[0][1]:+.2f}/{v[1][1]:+.2f})")
open(os.path.join(HERE, 'm3_cboe_tilt.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
