"""Commodity carry/backwardation proxy (17 Dec 2026, run I). Front-month funds (USO oil, UNG gas) vs 12-month-strip funds (USL, UNL):
when the front fund beat the strip fund over the last 21 days, the curve is likely in backwardation (positive roll yield; Koijen et al.
'Carry'). Rules (monthly, decided at month-end, 0.03%/side): A long USO if USO-USL 21d > 0 else cash; B long USL same rule (strip =
less roll pain); C same for UNG/UNL; D long DBC if USO-USL 21d > 0. Periods 2008-16 / 2017-26 (UNL from 2010).
Pass = Sharpe >= 0.8 and t >= 2 in the later period, positive earlier, and above buy & hold in both."""
import os, numpy as np, pandas as pd, yfinance as yf
H = os.path.dirname(os.path.abspath(__file__))
px = yf.download(['USO', 'USL', 'UNG', 'UNL', 'DBC', 'BIL'], start='2007-12-01', end='2026-12-17', auto_adjust=True, progress=False)['Close']
m = px.resample('ME').last(); r = m.pct_change()
d = px.pct_change(21).resample('ME').last()
cash = r['BIL'].fillna(0.0015)
def st(x, c):
    x = x.dropna(); ex = x - c.reindex(x.index); eq = (1 + x).cumprod()
    return dict(n=len(x), cagr=round((eq.iloc[-1] ** (12 / len(x)) - 1) * 100, 1), sharpe=round(ex.mean() / ex.std() * 12 ** .5, 2),
                t=round(ex.mean() / ex.std() * len(x) ** .5, 2), maxdd=round((eq / eq.cummax() - 1).min() * 100, 1))
rules = {'A USO if backw.': ('USO', d['USO'] - d['USL']), 'B USL if backw.': ('USL', d['USO'] - d['USL']),
         'C UNG if backw.': ('UNG', d['UNG'] - d['UNL']), 'D DBC if oil backw.': ('DBC', d['USO'] - d['USL'])}
rows = []
for per, a, b in [('2008-16', '2008', '2016'), ('2017-26', '2017', '2026')]:
    for k, (asset, s) in rules.items():
        pos = (s.shift(1) > 0).astype(float).where(s.shift(1).notna())
        x = (pos * r[asset] + (1 - pos) * cash - pos.diff().abs().fillna(0) * 0.0006).loc[a:b]
        rows.append(dict(rule=k, period=per, time_in=round(pos.loc[a:b].mean() * 100), **st(x, cash)))
        rows.append(dict(rule=f'  buy&hold {asset}', period=per, time_in=100, **st(r[asset].loc[a:b], cash)))
T = pd.DataFrame(rows); o = T.to_markdown(index=False); print(o)
open(os.path.join(H, 'm3_cmdty_carry.md'), 'w').write('# Commodity backwardation proxy (front vs 12-month funds) (17 Dec 2026, run I)\n\n' + __doc__ + '\n\n' + o + '\n')
