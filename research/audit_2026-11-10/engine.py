"""Independent re-implementation of Felix's v3s plan (audit, 10 Nov 2026). Written from the plan text, not from the repo code.
5-min bars for signals, 1-min bars for the exit path. Costs: $1.90 round-turn commission per MNQ (official Top One table)
+ 1 tick slippage on market entry, on stop exits and on the time exit; target = limit, no slippage."""
import pandas as pd, numpy as np, pickle, os
PT = 2.0; TICK = 0.25; COMM = 1.90
def load():
    b = pd.read_parquet('/home/claude/data/nq5_rth.parquet')
    m = pd.read_parquet('/home/claude/data/nq1.parquet').between_time('09:30', '15:59')
    d5 = {d: g for d, g in b.groupby(b.index.date) if len(g) >= 70}
    d1 = {d: g for d, g in m.groupby(m.index.date) if d in d5}
    return d5, d1
def path_exit(m, t0, side, e, stop, tgt, slip_ticks=1):
    """m: 1-min bars of the day. Walk from minute t0. Stop is checked before target inside a minute (conservative).
    Returns (exit price incl. slippage, exit time 'HH:MM')."""
    hm = m.index.strftime('%H:%M').values; H = m.high.values; L = m.low.values; O = m.open.values
    s = slip_ticks * TICK
    for j in range(np.searchsorted(hm, t0), len(m)):
        if hm[j] >= '15:55': return O[j] - side * s, hm[j]
        if (side > 0 and L[j] <= stop) or (side < 0 and H[j] >= stop):
            px = min(stop, O[j]) if side > 0 else max(stop, O[j])      # gap through the stop fills at the open
            return px - side * s, hm[j]
        if (side > 0 and H[j] >= tgt) or (side < 0 and L[j] <= tgt): return tgt, hm[j]
    return m.close.values[-1] - side * s, hm[-1]
def build(th=0.004, stopk=0.25, tgtA=2.0, tgtB=3.0, maxxA=2, maxxB=4, atA='10:30', atB='11:00', slip_ticks=1, natr=10):
    d5, d1 = load(); D = sorted(d5); rng = {d: d5[d].high.max() - d5[d].low.min() for d in D}
    rows = []
    for k, d in enumerate(D):
        if k < 60: continue
        g = d5[d]; m = d1[d]; t = list(g.index.strftime('%H:%M')); atr = np.mean([rng[p] for p in D[k - natr:k]])
        o = g.open.iloc[0]; tp = (g.high + g.low + g.close) / 3; v = g.volume.replace(0, 1); vw = ((tp * v).cumsum() / v.cumsum()).values
        c = g.close.values; stop = stopk * atr
        for name, at, tg, mx in (('A', atA, tgtA, maxxA), ('B', atB, tgtB, maxxB)):
            if at not in t: continue
            i = t.index(at); cc = c[i - 1]; mv = cc / o - 1
            sd = np.sign(c[:i] - vw[:i]); sd = sd[sd != 0]; x = int((np.diff(sd) != 0).sum())
            if name == 'A': side = 1 if (mv >= th and cc > vw[i - 1]) else (-1 if (mv <= -th and cc < vw[i - 1]) else 0)
            else: side = 1 if (cc > o and cc > vw[i - 1]) else (-1 if (cc < o and cc < vw[i - 1]) else 0)
            if not side: continue
            e0 = g.open.iloc[i]; r = dict(d=d, y=d.year, s=name, side=side, x=x, ok=x <= mx, stop=stop, atr=atr, mv=mv, e0=e0)
            for sgn, lab in ((side, 'w'), (-side, 'a')):     # w = with the rule, a = against (for the random-direction null)
                e = e0 + sgn * slip_ticks * TICK
                ex, xt = path_exit(m, at, sgn, e, e - sgn * stop, e + sgn * tg * stop, slip_ticks)
                r['pts_' + lab] = sgn * (ex - e) - COMM / PT; r['xt_' + lab] = xt     # net points per contract
                r['g_' + lab] = sgn * (ex - e0) + (0 if True else 0)
            rows.append(r)
    T = pd.DataFrame(rows); T['R'] = T.pts_w / T.stop; T['Ra'] = T.pts_a / T.stop
    return T, D[60:]
if __name__ == '__main__':
    T, D = build(); T.to_pickle('/home/claude/audit/T.pkl'); pickle.dump(D, open('/home/claude/audit/D.pkl', 'wb'))
    for s in 'AB':
        for nm, q in (('all signals', T[T.s == s]), ('with cross filter (v3s)', T[(T.s == s) & T.ok])):
            yr = q.groupby('y').R.mean(); se = q.R.std() / np.sqrt(len(q))
            print(f"{s} {nm}: n={len(q)} meanR={q.R.mean():+.3f} t={q.R.mean()/se:.2f} win%={100*(q.R>0).mean():.1f} yrs+={(yr>0).sum()}/{len(yr)} "
                  f"15-20={q[q.y<=2020].R.mean():+.3f} 21-25={q[q.y>2020].R.mean():+.3f} | AGAINST rule meanR={q.Ra.mean():+.3f}")
        print(T[(T.s == s) & T.ok].groupby('y').R.agg(['count', 'mean']).round(3).T.to_string())
