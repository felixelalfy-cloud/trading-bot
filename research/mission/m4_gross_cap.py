"""How much does the 1.9x gross cap cost, and which sleeve pays? (13 Dec 2026, worker)
Uses the live-code holdings of m4_replay*.py (2023-26). Live behaviour: positions already held keep their size; a NEW entry is
shrunk to the room left under cap x equity, in config order (mrd, pead, peadw, rot, tme, auct). Compared with no cap and with
alternative caps / sleeve weights. Cost 3 bp per side. In-sample period (yardstick only)."""
import numpy as np, pandas as pd
exec(open('m4_replay_pnl.py').read().split("rows = []")[0])
order = {'mrd': 0, 'pead': 1, 'rot': 2, 'tme': 3, 'auct': 4}
def run(target, cap):
    act = pd.DataFrame(0.0, index=target.index, columns=target.columns); prev = pd.Series(0.0, index=target.columns)
    for D in target.index:
        t = target.loc[D]; a = pd.Series(0.0, index=t.index)
        keep = (t != 0) & (prev != 0) & (np.sign(t) == np.sign(prev))
        a[keep] = prev[keep]
        room = cap - a.abs().sum()
        for s in sorted(t.index[(t != 0) & ~keep], key=lambda s: order[sleeve_of(s)]):
            w = np.sign(t[s]) * min(abs(t[s]), max(room, 0)); a[s] = w; room -= abs(w)
        act.loc[D] = a; prev = a
    return act
def run_res(target, cap, reserve=1.0):
    """alternative: non-MRD entries may not use the room MRD would need (reserve - MRD gross now)."""
    act = pd.DataFrame(0.0, index=target.index, columns=target.columns); prev = pd.Series(0.0, index=target.columns)
    mcols = [c for c in target.columns if sleeve_of(c) == 'mrd']
    for D in target.index:
        t = target.loc[D]; a = pd.Series(0.0, index=t.index)
        keep = (t != 0) & (prev != 0) & (np.sign(t) == np.sign(prev)); a[keep] = prev[keep]
        for s in sorted(t.index[(t != 0) & ~keep], key=lambda s: order[sleeve_of(s)]):
            room = cap - a.abs().sum()
            if sleeve_of(s) != 'mrd': room -= max(0.0, reserve - a[mcols].abs().sum())
            a[s] = np.sign(t[s]) * min(abs(t[s]), max(room, 0))
        act.loc[D] = a; prev = a
    return act
def perf(Wx):
    c = Wx.diff().abs().fillna(Wx.abs()) * 0.0003; x = (Wx * R - c).sum(axis=1)
    out = dict(cagr=round(((1 + x).prod() ** (252 / len(x)) - 1) * 100, 1), sharpe=round(x.mean() / x.std() * np.sqrt(252), 2),
               maxdd=round(((1 + x).cumprod() / (1 + x).cumprod().cummax() - 1).min() * 100, 1))
    for sl in order:
        cols = [k for k in Wx.columns if sleeve_of(k) == sl]; out[sl + '_pct_yr'] = round(((Wx[cols] * R[cols] - c[cols]).sum(axis=1)).mean() * 252 * 100, 2)
    return out
rows = []
def scale(W, f):
    W = W.copy()
    for k in W.columns:
        if sleeve_of(k) in f: W[k] = W[k] * f[sleeve_of(k)]
    return W
for nm, W0, cap in [('no cap', Wd, 99), ('live: cap 1.9', Wd, 1.9), ('cap 1.9, tme+auct 0.35', scale(Wd, {'tme': 0.7, 'auct': 0.7}), 1.9),
                    ('cap 1.9, rot+tme+auct 0.35', scale(Wd, {'rot': 0.7, 'tme': 0.7, 'auct': 0.7}), 1.9), ('cap 1.9, pead 7%/3.5%', scale(Wd, {'pead': 0.7}), 1.9),
                    ('cap 1.9 + MRD reserve 0.67', Wd, 100.67), ('cap 1.9 + MRD reserve 1.0', Wd, 101.0)]:
    A = (run_res(W0, 1.9, cap - 100) if cap > 99 else run(W0, cap)) if cap != 99 else W0
    r = perf(A); r['variant'] = nm; r['mrd_trimmed_days'] = int(((A < W0 - 1e-9) & (W0 > 0))[[c for c in W0.columns if sleeve_of(c) == 'mrd']].any(axis=1).sum()); rows.append(r)
o = pd.DataFrame(rows)[['variant', 'cagr', 'sharpe', 'maxdd', 'mrd_pct_yr', 'pead_pct_yr', 'rot_pct_yr', 'tme_pct_yr', 'auct_pct_yr', 'mrd_trimmed_days']].to_markdown(index=False)
print(o); open('m4_gross_cap.md', 'w').write('# 1.9x gross cap: cost and who pays (13 Dec 2026)\n\n' + __doc__ + '\n\n' + o + '\n')
