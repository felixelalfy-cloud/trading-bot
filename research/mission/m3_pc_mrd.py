"""Follow-up to m3_pc_oos.md (17 Dec 2026, run H): MRD entry days with equity put/call z > 1 earned +48/+32/+103 bp vs +9/+10/+18
(2007-12 / 2013-19 / 2020-26). Is that beyond 'high VIX'? Day-level HAC regression r ~ hiVIX + pcz>1 (+ VIX z as continuous control),
and a practical rule: MRD weight x1.5 on pcz>1 entry days (capped by 1.0 gross for MRD), else x1.0 -> Sharpe/CAGR/DD per period."""
import os, io, sys, numpy as np, pandas as pd, yfinance as yf, requests
import statsmodels.api as sm
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
import core_shadow as cs
HERE = os.path.dirname(os.path.abspath(__file__))
old = requests.get('https://cdn.cboe.com/resources/options/volume_and_call_put_ratios/equitypc.csv', timeout=60).text
o = pd.read_csv(io.StringIO(old), skiprows=2); o.columns = [c.strip() for c in o.columns]
o['DATE'] = pd.to_datetime(o.DATE.astype(str).str.strip(), format='mixed'); o = o.set_index('DATE')['P/C Ratio'].astype(float)
new = pd.read_csv(os.path.join(HERE, 'cboe_equity_pc.csv'), index_col=0, parse_dates=True).iloc[:, 0]
pc = pd.concat([o[o.index < new.index.min()], new]).sort_index()
t = requests.get("https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv", timeout=30).text
d = pd.read_csv(io.StringIO(t)); d.columns = [c.upper() for c in d.columns]
vix = pd.Series(d['CLOSE'].values, index=pd.to_datetime(d['DATE'])).sort_index()
px = yf.download(cs.MRD, start='2006-01-01', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']
s = pc.reindex(C.index).ffill(limit=3); z = (s.rolling(5).mean() - s.rolling(252, min_periods=200).mean()) / s.rolling(252, min_periods=200).std()
v = vix.reindex(C.index).ffill(); vz = (v - v.rolling(252, min_periods=200).mean()) / v.rolling(252, min_periods=200).std()
hv = (v > v.rolling(252, min_periods=200).median()).astype(float)
w = cs.weights(C.assign(TLT=C.QQQ, IAU=C.QQQ), H.assign(TLT=H.QQQ, IAU=H.QQQ), L.assign(TLT=L.QQQ, IAU=L.QQQ), start='2007-01-03')[cs.MRD]
R = C.pct_change().shift(-1)
def book(mult):
    ww = w.mul(mult, axis=0); ww = ww.div(np.maximum(ww.sum(axis=1), 1.0), axis=0)   # MRD gross never above 1.0
    return ((ww * R).sum(axis=1) - ww.diff().abs().sum(axis=1) * cs.COST).dropna()
def st(r):
    eq = (1 + r).cumprod(); return r.mean() / r.std() * np.sqrt(252), eq.iloc[-1] ** (252 / len(r)) - 1, (eq / eq.cummax() - 1).min()
pch = (z > 1).astype(float)
base = book(pd.Series(1.0, index=w.index)); tilt = book(1 + 0.5 * pch)
out = ['# MRD x equity put/call, controlled for VIX (17 Dec 2026, run H)\n', 'pc = equity P/C z (5d vs 252d) > 1. Regression on MRD-active days, HAC 5 lags. Tilt = MRD weights x1.5 on pc days, MRD gross capped at 1.0.\n',
       '| period | n | b(pc) bp | t | b(hiVIX) bp | t | b(VIX z) bp | t | live Sharpe/CAGR/DD | tilt Sharpe/CAGR/DD |', '|---|---|---|---|---|---|---|---|---|---|']
for lo, hi in [('2007', '2012'), ('2013', '2019'), ('2020', '2026')]:
    act = (w.sum(axis=1) > 0) & z.notna() & vz.notna()
    D = pd.DataFrame({'r': (w[act] * R[act]).sum(axis=1), 'pc': pch[act], 'hv': hv[act], 'vz': vz[act]}).loc[lo:hi].dropna()
    m = sm.OLS(D.r, sm.add_constant(D[['pc', 'hv', 'vz']])).fit(cov_type='HAC', cov_kwds={'maxlags': 5})
    a, b = st(base.loc[lo:hi]), st(tilt.loc[lo:hi])
    out.append(f"| {lo}-{hi} | {len(D)} | {m.params['pc']*1e4:+.1f} | {m.tvalues['pc']:+.2f} | {m.params['hv']*1e4:+.1f} | {m.tvalues['hv']:+.2f} | {m.params['vz']*1e4:+.1f} | {m.tvalues['vz']:+.2f} | {a[0]:.2f} / {a[1]*100:.1f}% / {a[2]*100:.0f}% | {b[0]:.2f} / {b[1]*100:.1f}% / {b[2]*100:.0f}% |")
out.append(f"\nShare of MRD-active days with pc z > 1: {pch[(w.sum(axis=1)>0)].mean()*100:.0f}%. Note: MRD gross is often already 1.0 on panic days (all 3 ETFs on) -> the cap limits the tilt.")
open(os.path.join(HERE, 'm3_pc_mrd.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
