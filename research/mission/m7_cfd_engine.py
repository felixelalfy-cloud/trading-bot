"""M7: a 'CFD engine' for a ~3,000 USD IBKR account (13 Dec 2026, worker): MRD on QQQ (CFD, 1x when signal) + tme long and
auct short on TLT (CFD, 1x notional). Costs as m7_mrd_cfd.py / m7_bond_cfd.py (min fee USD 1; financing FF +/- 1.5%).
Also option D (UCITS, no CFDs) for comparison and 1,150 / 5,750 USD sizes. Gross exposure up to 2x on overlap days."""
import io, urllib.request, numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats
px = yf.download(['QQQ', 'TLT'], start='2003-01-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']; R = C.pct_change().fillna(0); idx = C.index
dff = pd.read_csv(io.StringIO(urllib.request.urlopen('https://fred.stlouisfed.org/graph/fredgraph.csv?id=DFF', timeout=30).read().decode()), index_col=0, parse_dates=True).iloc[:, 0]
dff = pd.to_numeric(dff, errors='coerce').reindex(idx, method='ffill') / 100
nights = pd.Series(idx, index=idx).diff().dt.days.fillna(1); fl = (dff + 0.015) / 360 * nights; fs = -(dff - 0.015) / 360 * nights
c = C['QQQ']; ibs = (c - L['QQQ']) / (H['QQQ'] - L['QQQ']).replace(0, np.nan)
m = ((ibs < 0.3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float).shift(1).fillna(0)
pos = pd.Series(idx, index=idx).groupby([idx.year, idx.month]).transform(lambda g: np.arange(len(g))[::-1]); tme = (pos < 3).astype(float)
A = pd.to_datetime(pd.read_csv('auction_dates_30y.csv').date); au = pd.Series(0.0, index=idx)
for a in A:
    i = idx.searchsorted(a)
    if i < len(idx) and idx[i] == a: au.iloc[max(0, i - 4):i + 1] = 1.0
rows = []; yrs = {}
for acct in (1150, 3000, 5750):
    cs = 1.0 / acct + 0.0001
    mrd = m * (R['QQQ'] - fl) - m.diff().abs().fillna(0) * cs
    bond = tme * (R['TLT'] - fl) - tme.diff().abs().fillna(0) * cs + au * (-R['TLT'] - fs) - au.diff().abs().fillna(0) * cs
    for nm, x in [('MRD-QQQ CFD', mrd), ('bond CFD (tme+auct)', bond), ('CFD engine (both)', mrd + bond)]:
        row = dict(acct_usd=acct, what=nm)
        for per, a, b in [('06-15', '2006', '2015'), ('16-26', '2016', '2026')]:
            s = stats(x.loc[a:b]); row[f'sharpe {per}'] = s['sharpe']; row[f'cagr {per}'] = s['cagr']; row[f'dd {per}'] = s['maxdd']
        rows.append(row)
        if nm.startswith('CFD engine') and acct == 3000: yrs = (1 + x.loc['2006':]).groupby(x.loc['2006':].index.year).prod().sub(1).mul(100).round(1)
q = {p: stats(R['QQQ'].loc[a:b]) for p, a, b in [('06-15', '2006', '2015'), ('16-26', '2016', '2026')]}
o = pd.DataFrame(rows).to_markdown(index=False); print(o); print(yrs.to_dict())
open('m7_cfd_engine.md', 'w').write('# M7: CFD engine for a small IBKR account (13 Dec 2026)\n\n' + __doc__ + '\n\n' + o +
    f"\n\nQQQ b&h Sharpe {q['06-15']['sharpe']}/{q['16-26']['sharpe']}, CAGR {q['06-15']['cagr']}/{q['16-26']['cagr']}, DD {q['06-15']['maxdd']}/{q['16-26']['maxdd']}.\n"
    f"3,000 USD CFD engine per year (%): {yrs.to_dict()}; years up {(yrs > 0).sum()} of {len(yrs)}\n")
