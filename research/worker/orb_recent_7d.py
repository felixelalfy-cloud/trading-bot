# 10 Dec 2026: same as orb_recent_window.py with 7 trading days left (10-18 Dec), no Fed day.
"""7 Dec 2026 night: Felix's ORB 30 rule (cap-40 stop, 3R, one try) judged on the LAST 20 trading days (his own rule: judge on recent live),
vs last 50/60. Then the 758 pass sim (fixed 6 / 4 / 3 MNQ, Fed day half) with the R distribution of each window.
Engine = orb_stopw_recent.py (NQ=F 5m, yfinance 60d). 758: $50,192, floor 48,000, target 53,000, 10 trading days 7-18 Dec."""
import numpy as np, pandas as pd
src = open('research/worker/orb_stopw_recent.py').read().split("print(f'days")[0]
ns = {}; exec(src, ns)
D = ns['D']; rows = []
for d in D:
    q = ns['sim'](ns['BY'][d], d, 40)
    rows.append(dict(d=d, R=q['R'] if q else np.nan, st=q['st'] if q else np.nan, side=q['side'] if q else ''))
f = pd.DataFrame(rows).set_index('d')
print(f"days {len(D)} {D[0]}..{D[-1]}")
print(f.tail(22).round(2).to_string())
for n in [10, 20, 30, 40, len(D)]:
    z = f.iloc[-n:].dropna()
    print(f"last {n:2d}d: trades {len(z):2d} avgR {z.R.mean():+.2f} sumR {z.R.sum():+5.1f} win {100*(z.R>0).mean():.0f}%")
# block: days -60..-20 vs last 20
a = f.iloc[:-20].dropna(); b = f.iloc[-20:].dropna()
print(f"before last20: n{len(a)} {a.R.mean():+.2f} | last20: n{len(b)} {b.R.mean():+.2f}")
# bootstrap: chance a +0.36R/35%-win system shows last-20 sum <= observed
rng = np.random.default_rng(1); full = f.dropna().R.values
obs = b.R.sum(); sims = [rng.choice(full, len(b)).sum() for _ in range(20000)]
print(f"P(sum over {len(b)} trades <= {obs:+.1f}R | full-window dist) = {np.mean(np.array(sims) <= obs):.1%}")
FLOOR, TGT, ND, FOMC = 48000, 53000, 7, -1
def run(R, ST, P, m0, N=20000, seed=7):
    rng = np.random.default_rng(seed); ps = br = 0
    for _ in range(N):
        b = 50192.2; res = None
        for dd in range(ND):
            m = m0 // 2 if dd == FOMC else m0
            if rng.random() > P: continue
            i = rng.integers(len(R)); r = R[i] - (0.25 if dd == FOMC else 0)
            b += r * ST[i] * 2 * m - 1.9 * m
            if b <= FLOOR: res = 'b'; break
            if b >= TGT: res = 'p'; break
        ps += res == 'p'; br += res == 'b'
    return ps / N, br / N
for name, z in [('last50+', f.dropna()), ('last20', b), ('no-edge', None)]:
    zz = f.dropna() if z is None else z
    R = zz.R.values - (zz.R.mean() if z is None else 0); ST = zz.st.values
    P = len(zz) / (len(f) if z is not b else 20)
    out = ' | '.join(f"{m} MNQ {run(R, ST, P, m)[0]:.0%}/{run(R, ST, P, m)[1]:.0%}" for m in [3, 4, 6, 8])
    print(f"{name:8s} avgR {R.mean():+.2f} p_trade {P:.0%}: pass/breach {out}")
