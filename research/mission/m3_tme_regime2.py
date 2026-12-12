"""13 Dec 2026 (worker): follow-up to m3_tme_regime: remove plain trend drift. For each regime (63d yield trend up/down at the
start), compare the last-3-day change with ALL other 3-day changes that start in the same regime (non-overlapping, step 3)."""
import pandas as pd, numpy as np
rows = []
for n in ['DGS5', 'DGS10']:
    y = pd.to_numeric(pd.read_csv(f'fred_{n}.csv', index_col=0, parse_dates=True).iloc[:, 0], errors='coerce').dropna(); y = y[y.index >= '1985-01-01']
    ix = y.index; win_start = set()
    for _, d in pd.Series(ix, ix).groupby([ix.year, ix.month]):
        if len(d) >= 10: win_start.add(d.iloc[-4])
    win_days = set()
    for _, d in pd.Series(ix, ix).groupby([ix.year, ix.month]):
        if len(d) >= 10: win_days |= set(d.iloc[-4:])
    ch = (y.shift(-3) - y) * 100; tr = (y - y.shift(63)) * 100
    F = pd.DataFrame(dict(ch=ch, tr=tr)).dropna(); F['win'] = F.index.isin(list(win_start))
    # baseline: starts not touching any window day, every 3rd day
    base_ok = [not any(ix[min(i + k, len(ix) - 1)] in win_days for k in range(4)) for i in range(len(ix))]
    F['base'] = pd.Series(base_ok, ix).reindex(F.index) & (np.arange(len(F)) % 3 == 0)
    for a, b in [('1986', '2005'), ('2006', '2026')]:
        f = F.loc[a:b]
        for name, m in [('rising', f.tr > 0), ('falling', f.tr <= 0)]:
            w, o = f[m & f.win].ch, f[m & f.base].ch
            rows.append(dict(yld=n, period=f'{a}-{b}', regime=name, n_win=len(w), win_bp=round(w.mean(), 2), base_bp=round(o.mean(), 2),
                             excess_bp=round(w.mean() - o.mean(), 2), t=round((w.mean() - o.mean()) / np.sqrt(w.var() / len(w) + o.var() / len(o)), 2)))
D = pd.DataFrame(rows); print(D.to_string())
open('m3_tme_regime2.md', 'w').write("# tme by yield trend, vs same-regime baseline (13 Dec 2026)\n\n" + D.to_markdown(index=False) + "\n")
