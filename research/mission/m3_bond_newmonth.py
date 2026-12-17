"""Bond 'hangover' after the month-end rally (17 Dec 2026, run I). tme buys the last 3 days; do long bonds give it back on the first
trading days of the new month (index-extension demand gone)? If yes, a short (or simply: no long) for days +1..+k is a cheap add-on.
Daily returns of TLT/IEF/AGG (and 30y yields DGS30 1986+ for a long sample, sign flipped: falling yield = bond up) on new-month day
1, 2, 3 and days 1-3 vs other days (excluding the tme window). Periods 1986-2005 (yields only) / 2006-15 / 2016-26. Pass = same sign,
t >= 2 in all available periods."""
import os, subprocess, numpy as np, pandas as pd, yfinance as yf
H = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(H, 'fred_DGS30.csv')
if not os.path.exists(p): open(p, 'w').write(subprocess.run(['curl', '-sL', 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS30'], capture_output=True, text=True).stdout)
y = pd.read_csv(p); y.columns = ['date', 'v']; y = pd.to_numeric(y.set_index(pd.to_datetime(y['date']))['v'], errors='coerce').dropna()
px = yf.download(['TLT', 'IEF', 'AGG'], start='2003-01-01', end='2026-12-17', auto_adjust=True, progress=False)['Close']
ser = {'TLT': px.TLT.pct_change() * 1e4, 'IEF': px.IEF.pct_change() * 1e4, 'AGG': px.AGG.pct_change() * 1e4, '-dDGS30 (bp yld)': -y.diff() * 100}
rows = []
for k, s in ser.items():
    s = s.dropna(); idx = s.index; g = pd.Series(idx, index=idx).groupby([idx.year, idx.month])
    fwd = g.transform(lambda x: np.arange(len(x))) + 1; back = g.transform(lambda x: np.arange(len(x))[::-1])
    for per, a, b in [('1986-05', '1986', '2005'), ('2006-15', '2006', '2015'), ('2016-26', '2016', '2026')]:
        x = s.loc[a:b]
        if len(x) < 500: continue
        f = fwd.loc[x.index]; bk = back.loc[x.index]
        other = x[(f > 3) & (bk > 2)]
        r = {'series': k, 'period': per}
        for lab, m in [('d1', f == 1), ('d2', f == 2), ('d3', f == 3), ('d1-3', f <= 3), ('tme(last3)', bk <= 2)]:
            z = x[m]; t = (z.mean() - other.mean()) / np.sqrt(z.var() / len(z) + other.var() / len(other))
            r[lab] = f'{z.mean():+.1f} (t {t:+.1f})'
        r['other'] = round(other.mean(), 1); rows.append(r)
T = pd.DataFrame(rows); o = T.to_markdown(index=False); print(o)
open(os.path.join(H, 'm3_bond_newmonth.md'), 'w').write('# Bonds on the first days of the month (17 Dec 2026, run I)\n\n' + __doc__ + '\nNote: ETF rows labelled 1986-05 cover 2003-05 (ETF start).\n\nUnits: bp per day (ETF return, or yield change with sign flipped). t = vs other days.\n\n' + o + '\n')
