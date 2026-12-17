"""IBKR option D: size the Nasdaq part by IMPLIED vol (Cboe VXN, 2009+) instead of 21d realized vol? (17 Dec 2026, run H)
Live rule: Nasdaq part = 50% x min(1, 15% / vol), monthly, 10-pt band, 1.40 EUR/ticket on 1,000 EUR (tools/optd_shadow.py).
Variant: vol = VXN/100 at month end, target scaled so the AVERAGE Nasdaq weight matches the live rule over 2010-2016 (fit half);
judged on 2017-2026 (unseen half). Pass = unseen Sharpe up >= 0.05 and max DD not worse."""
import sys, os, io, numpy as np, pandas as pd, yfinance as yf, requests
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
import optd_shadow as od
HERE = os.path.dirname(os.path.abspath(__file__))
t = requests.get("https://cdn.cboe.com/api/global/us_indices/daily_prices/VXN_History.csv", timeout=30).text
d = pd.read_csv(io.StringIO(t)); d.columns = [c.upper() for c in d.columns]
vxn = pd.Series(d['CLOSE'].values, index=pd.to_datetime(d['DATE'])).sort_index() / 100
px = yf.download(["QQQ", "TLT", "GLD", "SHY"], start="2008-06-01", auto_adjust=True, progress=False)["Close"].dropna()
vxn = vxn.reindex(px.index).ffill()
orig = od.weights

def make_weights(target, use_vxn):
    def weights(p):
        R = p.pct_change(); idx = p.index
        vol = vxn.reindex(idx) if use_vxn else R["QQQ"].rolling(21).std() * np.sqrt(252)
        mom = p / p.shift(126) - 1
        me = [idx[idx <= x][-1] for x in p.resample("ME").last().index if idx[idx <= x].size]
        rows = {}
        for x in me:
            v = vol.loc[x]
            q = min(1.0, target / v) if v == v and v > 0 else 0.0
            w = {"QQQ": 0.5 * q, "TLT": 0.0, "GLD": 0.0, "SHY": 0.5 * (1 - q)}
            m = mom.loc[x, ["TLT", "GLD"]].dropna(); m = m[m > 0]
            if len(m): w[m.idxmax()] += 0.5
            else: w["SHY"] += 0.5
            rows[x] = w
        return pd.DataFrame(rows).T
    return weights

def stats(r):
    eq = (1 + r).cumprod(); y = len(r) / 252
    return eq.iloc[-1] ** (1 / y) - 1, r.mean() / r.std() * np.sqrt(252), (eq / eq.cummax() - 1).min()

def go(target, use_vxn, start):
    od.weights = make_weights(target, use_vxn)
    r, W, q = od.run(px, start=start)
    od.weights = orig
    return r, W

base_r, base_W = go(0.15, False, "2010-01-04")
fit = base_W.loc["2010":"2016", "QQQ"].mean()
best = None
for tg in np.arange(0.10, 0.40, 0.005):
    _, W = go(tg, True, "2010-01-04")
    m = W.loc["2010":"2016", "QQQ"].mean()
    if best is None or abs(m - fit) < best[1]: best = (tg, abs(m - fit))
tg = best[0]
var_r, var_W = go(tg, True, "2010-01-04")
out = ['# Option D: Nasdaq sizing by implied vol (VXN) vs 21d realized (17 Dec 2026, run H)\n',
       f'VXN target {tg:.3f} chosen so the average Nasdaq weight in 2010-16 matches the live rule ({fit:.3f}). 1,000 EUR account, 1.40 EUR/ticket.\n',
       '| period | live CAGR | live Sharpe | live DD | VXN CAGR | VXN Sharpe | VXN DD | avg Nasdaq w live/VXN |', '|---|---|---|---|---|---|---|---|']
for lo, hi in [('2010', '2016'), ('2017', '2026'), ('2020', '2020'), ('2022', '2022'), ('2025', '2026')]:
    a, b = stats(base_r.loc[lo:hi]), stats(var_r.loc[lo:hi])
    out.append(f'| {lo}-{hi} | {a[0]*100:.1f}% | {a[1]:.2f} | {a[2]*100:.1f}% | {b[0]*100:.1f}% | {b[1]:.2f} | {b[2]*100:.1f}% | {base_W.loc[lo:hi,"QQQ"].mean():.2f}/{var_W.loc[lo:hi,"QQQ"].mean():.2f} |')
a, b = stats(base_r.loc['2017':]), stats(var_r.loc['2017':])
ok = b[1] - a[1] >= 0.05 and b[2] >= a[2] - 0.005
out.append(f"\nVerdict (unseen 2017-26): Sharpe {a[1]:.2f} -> {b[1]:.2f}, DD {a[2]*100:.1f}% -> {b[2]*100:.1f}% -> {'PASS' if ok else 'FAIL (keep realized vol)'}")
out.append(f"Today: VXN {vxn.iloc[-1]*100:.1f}% vs 21d realized {px['QQQ'].pct_change().rolling(21).std().iloc[-1]*np.sqrt(252)*100:.1f}% -> Nasdaq weight live {0.5*min(1,0.15/(px['QQQ'].pct_change().rolling(21).std().iloc[-1]*np.sqrt(252))):.2f} vs VXN {0.5*min(1,tg/vxn.iloc[-1]):.2f}")
open(os.path.join(HERE, 'm7_optd_vxn.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
