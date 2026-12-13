"""M7: bond-calendar trades (tme long, auct short) via IBKR US-ETF CFD on TLT, small account (13 Dec 2026, worker).
tme: long TLT CFD over the last 3 trading days of each month (entry close day -4). auct: short TLT CFD over return days -4..0
of each 30y auction. Fee max(1 USD, 0.005/sh) per order, half-spread 0.01%. Financing: long pays FedFunds+1.5%,
short receives FedFunds-1.5% (negative = pays), per calendar night. Account 1,150 / 3,000 USD; notional 1x / 2x / 3x.
Unseen-ish split 2006-15 / 2016-26 (tme found on 1986-2026 yields, auct 2006-26)."""
import io, urllib.request, numpy as np, pandas as pd, yfinance as yf
from lib import stats
C = yf.download('TLT', start='2003-01-01', end='2026-12-12', auto_adjust=True, progress=False)['Close'].squeeze()
r = C.pct_change().fillna(0); idx = C.index
dff = pd.read_csv(io.StringIO(urllib.request.urlopen('https://fred.stlouisfed.org/graph/fredgraph.csv?id=DFF', timeout=30).read().decode()), index_col=0, parse_dates=True).iloc[:, 0]
dff = pd.to_numeric(dff, errors='coerce').reindex(idx, method='ffill') / 100
nights = pd.Series(idx, index=idx).diff().dt.days.fillna(1)
pos = pd.Series(idx, index=idx).groupby([idx.year, idx.month]).transform(lambda g: np.arange(len(g))[::-1])
tme = (pos < 3).astype(float)                                  # held on return days = last 3
A = pd.to_datetime(pd.read_csv('auction_dates_30y.csv').date); au = pd.Series(0.0, index=idx)
for a in A:
    i = idx.searchsorted(a)
    if i < len(idx) and idx[i] == a: au.iloc[max(0, i - 4):i + 1] = 1.0
rows = []
for acct in (1150, 3000):
    for lev in (1, 2, 3):
        N = acct * lev; cs = max(1.0, 0.005 * N / 90) / N + 0.0001
        f_long = (dff + 0.015) / 360 * nights; f_short = -(dff - 0.015) / 360 * nights   # cost per unit notional
        legs = {'tme': lev * (tme * (r - f_long) - tme.diff().abs().fillna(0) * cs),
                'auct': lev * (au * (-r - f_short) - au.diff().abs().fillna(0) * cs)}
        legs['both'] = legs['tme'] + legs['auct']
        for nm, x in legs.items():
            row = dict(acct_usd=acct, lev=lev, leg=nm, fee_side_pct=round(cs * 100, 3))
            for per, a, b in [('06-15', '2006', '2015'), ('16-26', '2016', '2026')]:
                s = stats(x.loc[a:b]); row[f'sharpe {per}'] = s['sharpe']; row[f'cagr {per}'] = s['cagr']; row[f'dd {per}'] = s['maxdd']
            rows.append(row)
o = pd.DataFrame(rows).to_markdown(index=False); print(o)
open('m7_bond_cfd.md', 'w').write('# M7: tme/auct via TLT CFDs at IBKR (13 Dec 2026)\n\n' + __doc__ + '\n\n' + o + '\n')
