"""13 Dec 2026 (worker): is the 30y pre-auction yield rise regime-dependent (63d yield trend at entry)? Window change (day -5 ->
auction close) vs same-regime baseline of all other 5-day changes (non-overlapping), 2006-15 / 2016-26, DGS30."""
import pandas as pd, numpy as np
y = pd.to_numeric(pd.read_csv('fred_DGS30.csv', index_col=0, parse_dates=True).iloc[:, 0], errors='coerce').dropna(); y = y[y.index >= '2005-01-01']
ix = y.index; A = pd.to_datetime(pd.read_csv('auction_dates_30y.csv').date)
starts = set(); wd = set()
for a in A:
    i = ix.searchsorted(a)
    if i < len(ix) and ix[i] == a and i >= 5: starts.add(ix[i - 5]); wd |= set(ix[i - 5:i + 1])
ch = (y.shift(-5) - y) * 100; tr = (y - y.shift(63)) * 100
F = pd.DataFrame(dict(ch=ch, tr=tr)).dropna(); F['win'] = F.index.isin(list(starts))
ok = pd.Series([not any(ix[min(i + k, len(ix) - 1)] in wd for k in range(6)) for i in range(len(ix))], ix)
F['base'] = ok.reindex(F.index) & (np.arange(len(F)) % 5 == 0)
rows = []
for a, b in [('2006', '2015'), ('2016', '2026')]:
    f = F.loc[a:b]
    for name, m in [('rising', f.tr > 0), ('falling', f.tr <= 0)]:
        w, o = f[m & f.win].ch, f[m & f.base].ch
        rows.append(dict(period=f'{a}-{b}', regime=name, n=len(w), win_bp=round(w.mean(), 2), base_bp=round(o.mean(), 2), excess=round(w.mean() - o.mean(), 2),
                         t=round((w.mean() - o.mean()) / np.sqrt(w.var() / len(w) + o.var() / len(o)), 2)))
D = pd.DataFrame(rows); print(D.to_string())
open('m3_auct_regime.md', 'w').write("# 30y pre-auction window by 63d yield trend (13 Dec 2026)\n\n" + D.to_markdown(index=False) + "\n")
