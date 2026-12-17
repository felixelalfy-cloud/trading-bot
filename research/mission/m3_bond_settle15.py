"""Treasury mid-month settlement (17 Dec 2026, run I). Coupon notes/bonds settle on the 15th (biggest in refunding months Feb/May/Aug/Nov,
when the 3y/10y/30y refunding settles). Dealers must finance new supply into settlement -> long bonds weaker on the 3 trading days up to
the settlement day, then relief? TLT daily returns on days -2..0 and +1..+2 around the first trading day >= 15th, refunding months vs
other months, vs all other days (excluding the tme window). Periods 2003-14 / 2015-26; 30y yields (DGS30) 1986-2002 as an extra test.
Pass = same sign, t >= 2 in all periods."""
import os, numpy as np, pandas as pd, yfinance as yf
H = os.path.dirname(os.path.abspath(__file__))
y = pd.read_csv(os.path.join(H, 'fred_DGS30.csv')); y.columns = ['date', 'v']
y = pd.to_numeric(y.set_index(pd.to_datetime(y['date']))['v'], errors='coerce').dropna()
tlt = yf.download('TLT', start='2002-07-01', end='2026-12-17', auto_adjust=True, progress=False)['Close'].squeeze()
ser = {'TLT bp': tlt.pct_change() * 1e4, '-dDGS30 bp(yld)': -y.diff() * 100}
rows = []
for k, s in ser.items():
    s = s.dropna(); idx = s.index; pos = pd.Series(np.nan, index=idx)
    for (yy, mm), g in pd.Series(idx, index=idx).groupby([idx.year, idx.month]):
        st = g[g.dt.day >= 15]
        if not len(st): continue
        i0 = idx.get_loc(st.iloc[0])
        for o in range(-2, 3):
            if 0 <= i0 + o < len(idx): pos.iloc[i0 + o] = o
    back = pd.Series(idx, index=idx).groupby([idx.year, idx.month]).transform(lambda x: np.arange(len(x))[::-1])
    refm = pd.Series(idx.month.isin([2, 5, 8, 11]), index=idx)
    for per, a, b in [('1986-2002', '1986', '2002'), ('2003-14', '2003', '2014'), ('2015-26', '2015', '2026')]:
        x = s.loc[a:b]
        if len(x) < 1000: continue
        p = pos.loc[x.index]; other = x[p.isna() & (back.loc[x.index] > 2)]
        r = {'series': k, 'period': per}
        for lab, m in [('pre -2..0 refund', p.between(-2, 0) & refm.loc[x.index]), ('pre -2..0 other', p.between(-2, 0) & ~refm.loc[x.index]),
                       ('post +1..+2 refund', p.between(1, 2) & refm.loc[x.index]), ('post +1..+2 other', p.between(1, 2) & ~refm.loc[x.index])]:
            z = x[m]; t = (z.mean() - other.mean()) / np.sqrt(z.var() / len(z) + other.var() / len(other))
            r[lab] = f'{z.mean():+.1f} (t {t:+.1f})'
        rows.append(r)
T = pd.DataFrame(rows); o = T.to_markdown(index=False); print(o)
open(os.path.join(H, 'm3_bond_settle15.md'), 'w').write('# Treasury mid-month settlement and long bonds (17 Dec 2026, run I)\n\n' + __doc__ + '\n\nbp per day; t vs other days (tme window excluded).\n\n' + o + '\n')
