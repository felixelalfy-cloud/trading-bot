"""M7: MRD via IBKR US ETF CFDs (13 Dec 2026, worker). IBKR Ireland: EEA retail cannot buy US ETFs (no KID) 'but they can be
traded as CFDs'. US share CFD commission USD 0.005/share, min USD 1.00/order (interactivebrokers.ie commissions-cfd-share).
Long financing assumed benchmark (Fed funds, FRED DFF) + 1.5%/yr, per calendar night held. Half-spread 0.01%.
Same MRD signal as m7_cost_size.py (QQQ/SMH/XLK). Variants: account 1,150 / 3,000 / 5,750 USD; 'QQQ only' (100% slot) vs
'3 slots' (1/3 each); leverage 1x or 2x (ESMA retail share-CFD margin 20% -> max 5x). Unseen 2006-15 and fit 2016-26.
Whole shares ignored (price level differs historically); min-fee effect is modelled exactly."""
import io, urllib.request, numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats
px = yf.download(['QQQ','SMH','XLK'], start='2003-01-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']; R = C.pct_change(); idx = C.index
dff = pd.read_csv(io.StringIO(urllib.request.urlopen('https://fred.stlouisfed.org/graph/fredgraph.csv?id=DFF', timeout=30).read().decode()), index_col=0, parse_dates=True).iloc[:, 0]
dff = pd.to_numeric(dff, errors='coerce').reindex(idx, method='ffill') / 100
nights = pd.Series(idx, index=idx).diff().dt.days.fillna(1)
fin = (dff + 0.015) / 360 * nights          # charged on the day after each held night
P = {}
for s in ['QQQ','SMH','XLK']:
    c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]).replace(0, np.nan)
    P[s] = ((ibs < 0.3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float).shift(1).fillna(0)
qqq_bh = R['QQQ']
rows = []
for acct in (1150, 3000, 5750):
    for nm, syms in [('QQQ only', ['QQQ']), ('3 slots', ['QQQ','SMH','XLK'])]:
        for lev in (1, 2):
            w = lev / len(syms); notional = acct * w
            cside = max(1.0, 0.005 * notional / 500) / notional + 0.0001   # ~500 USD/share -> per-share fee tiny; min 1 USD binds
            x = sum(w * (P[s] * (R[s] - fin) - P[s].diff().abs().fillna(0) * cside) for s in syms)
            row = dict(acct_usd=acct, variant=nm, lev=lev, cost_side_pct=round(cside * 100, 3))
            for per, a, b in [('06-15', '2006', '2015'), ('16-26', '2016', '2026')]:
                s_ = stats(x.loc[a:b]); row[f'sharpe {per}'] = s_['sharpe']; row[f'cagr {per}'] = s_['cagr']; row[f'dd {per}'] = s_['maxdd']
            rows.append(row)
D = pd.DataFrame(rows)
bh = {per: stats(qqq_bh.loc[a:b]) for per, a, b in [('06-15', '2006', '2015'), ('16-26', '2016', '2026')]}
md = ['# M7: MRD via IBKR US ETF CFDs (13 Dec 2026)\n', __doc__, '', D.to_markdown(index=False), '',
      f"QQQ buy & hold: Sharpe {bh['06-15']['sharpe']} / {bh['16-26']['sharpe']}, CAGR {bh['06-15']['cagr']} / {bh['16-26']['cagr']}, DD {bh['06-15']['maxdd']} / {bh['16-26']['maxdd']}."]
open('m7_mrd_cfd.md', 'w').write('\n'.join(md)); print('\n'.join(md[2:]))
