"""17 Dec 2026 (worker, run N): US macro SURPRISES (actual minus consensus) - NEW data: Nasdaq economic calendar (econ_us.csv, 2010-26).
Earlier tests used only release DATES (m3_macro_days*, m3_jobs_day). Pre-registered:
 growth events (+ = stronger economy): Nonfarm Payrolls, ADP Nonfarm Employment Change, ISM Manufacturing PMI, ISM Non-Manufacturing PMI,
   Retail Sales, Philadelphia Fed Manufacturing Index, NY Empire State Manufacturing Index, Durable Goods Orders, CB Consumer Confidence,
   Initial Jobless Claims (sign flipped), Unemployment Rate (sign flipped);
 inflation events (+ = hotter): CPI, Core CPI, PPI, Core PPI, Core PCE Price Index.
Surprise z = (actual - consensus) / expanding std of past surprises of the same event (>= 12 past obs; point-in-time). Daily scores
G (growth) and I (inflation) = sum of z of releases that day before 15:50 NY. Tests on event days, per period 2011-18 / 2019-26:
 (1) reaction check: close d-1 -> close d (sign should be: G+ -> QQQ up / TLT down);
 (2) DRIFT (what the 15:50 engine could trade): close d -> close d+1 and d -> d+5, regression on G and I, t-stats.
 (3) surprise-index momentum: month-end 30-day sum of G (and I) -> next-month QQQ and TLT return.
Pass for a sleeve = drift slope same sign and |t| >= 2 in BOTH periods, and a simple sign-trade Sharpe >= 0.8 after 0.03%/side."""
import os, re, warnings, numpy as np, pandas as pd, yfinance as yf
warnings.filterwarnings('ignore')
H = os.path.dirname(os.path.abspath(__file__))
E = pd.read_csv(os.path.join(H, 'econ_us.csv'))
GROWTH = {'Nonfarm Payrolls': 1, 'ADP Nonfarm Employment Change': 1, 'ISM Manufacturing PMI': 1, 'ISM Non-Manufacturing PMI': 1,
          'Retail Sales': 1, 'Philadelphia Fed Manufacturing Index': 1, 'NY Empire State Manufacturing Index': 1,
          'Durable Goods Orders': 1, 'CB Consumer Confidence': 1, 'Initial Jobless Claims': -1, 'Unemployment Rate': -1}
INFL = {'CPI': 1, 'Core CPI': 1, 'PPI': 1, 'Core PPI': 1, 'Core PCE Price Index': 1}
def num(x):
    if not isinstance(x, str): return np.nan
    m = re.match(r'^\s*(-?[\d.]+)\s*([KMBT%]?)', x.replace(',', ''))
    if not m: return np.nan
    v = float(m.group(1)); return v * {'K': 1e3, 'M': 1e6, 'B': 1e9, 'T': 1e12}.get(m.group(2), 1)
E['a'], E['c'] = E.actual.map(num), E.consensus.map(num)
E['ev'] = E.event.str.strip()
E = E[E.ev.isin(list(GROWTH) + list(INFL)) & E.a.notna() & E.c.notna()].copy()
E['t'] = pd.to_datetime(E.gmt, format='%H:%M', errors='coerce')
E = E[(E.t.dt.hour * 60 + E.t.dt.minute) <= 15 * 60 + 30]       # released before the engine's 15:50 decision
E['date'] = pd.to_datetime(E.date)
E = E.sort_values('date').drop_duplicates(['date', 'ev'])
E['s'] = E.a - E.c
E['sd'] = E.groupby('ev').s.transform(lambda x: x.shift(1).expanding(12).std())
E['z'] = (E.s / E.sd).clip(-4, 4)
E['sign'] = E.ev.map({**GROWTH, **INFL})
E['grp'] = np.where(E.ev.isin(list(GROWTH)), 'G', 'I')
E = E.dropna(subset=['z'])
print('usable releases', len(E), E.groupby('grp').size().to_dict())
day = E.assign(zz=E.z * E.sign).pivot_table(index='date', columns='grp', values='zz', aggfunc='sum').fillna(0)
px = yf.download(['QQQ', 'TLT', 'SPY'], start='2010-01-01', end='2026-12-17', auto_adjust=True, progress=False)['Close']
r = px.pct_change()
f1, f5 = px.shift(-1) / px - 1, px.shift(-5) / px - 1
day = day.reindex(px.index).dropna(how='all').fillna(0)
day = day[(day.G != 0) | (day.I != 0)]
def ols(y, X):
    X = np.column_stack([np.ones(len(X)), X]); b = np.linalg.lstsq(X, y, rcond=None)[0]; e = y - X @ b
    se = np.sqrt(e @ e / (len(y) - X.shape[1]) * np.linalg.inv(X.T @ X).diagonal()); return b[1:], b[1:] / se[1:]
rows = []
for per, a, b in [('2011-18', '2011', '2018'), ('2019-26', '2019', '2026')]:
    d = day.loc[a:b]
    for asset in ['QQQ', 'TLT']:
        for lab, y in [('react d', r[asset]), ('drift d+1', f1[asset]), ('drift d+5', f5[asset])]:
            yy = y.reindex(d.index); ok = yy.notna(); bb, tt = ols(yy[ok].values * 1e4, d[ok][['G', 'I']].values)
            rows.append(dict(period=per, asset=asset, horizon=lab, n=int(ok.sum()), G_bp_per_z=round(bb[0], 1), G_t=round(tt[0], 2), I_bp_per_z=round(bb[1], 1), I_t=round(tt[1], 2)))
T = pd.DataFrame(rows); print(T.to_string())
# surprise index momentum (monthly)
Gd = E[E.grp == 'G'].assign(zz=lambda x: x.z * x.sign).groupby('date').zz.sum().reindex(pd.date_range('2010-01-01', '2026-12-16'), fill_value=0)
Id = E[E.grp == 'I'].assign(zz=lambda x: x.z * x.sign).groupby('date').zz.sum().reindex(pd.date_range('2010-01-01', '2026-12-16'), fill_value=0)
idx30 = pd.DataFrame(dict(G=Gd.rolling(30).sum(), I=Id.rolling(30).sum())).resample('ME').last()
mret = px.resample('ME').last().pct_change().shift(-1)
mrows = []
for per, a, b in [('2011-18', '2011', '2018'), ('2019-26', '2019', '2026')]:
    j = pd.concat([idx30, mret], axis=1).loc[a:b].dropna()
    for asset in ['QQQ', 'TLT']:
        bb, tt = ols(j[asset].values * 100, j[['G', 'I']].values)
        mrows.append(dict(period=per, asset=asset, months=len(j), G_pct_per_unit=round(bb[0], 3), G_t=round(tt[0], 2), I_pct_per_unit=round(bb[1], 3), I_t=round(tt[1], 2)))
Mo = pd.DataFrame(mrows); print(Mo.to_string())
open(os.path.join(H, 'm3_macro_surprise.md'), 'w').write('# US macro surprises (actual - consensus) (17 Dec 2026, run N)\n\n' + __doc__ + '\n\nusable releases: '
    + str(E.groupby('grp').size().to_dict()) + ', per year: ' + str(E.date.dt.year.value_counts().sort_index().to_dict()) + '\n\n## Event-day regressions (bp per unit z)\n\n'
    + T.to_markdown(index=False) + '\n\n## 30-day surprise index -> next month (%)\n\n' + Mo.to_markdown(index=False) + '\n')
