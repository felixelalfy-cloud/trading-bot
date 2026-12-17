"""17 Dec 2026 (worker, run N): what caused the 2026 engine-core drawdown (-21.8%, deepest since 2005)? Peak/trough dates and the
P&L of each sleeve (MRD, ROT, tme, auct) between them. Sleeve split: core_shadow.weights gives MRD vs ROT weights."""
import os, sys, numpy as np, pandas as pd, yfinance as yf
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(H)), 'tools'))
import core_shadow as cs
px = yf.download(cs.MRD + cs.ROT, start='2024-06-01', end='2026-12-17', auto_adjust=True, progress=False)
C, Hh, L = px['Close'], px['High'], px['Low']
W = cs.weights(C, Hh, L, start='2025-01-01')
R = C.pct_change()
Wl = W.shift(1).reindex(R.index).fillna(0)
contrib = (Wl * R[W.columns]).fillna(0)
mrd = contrib[[c for c in W.columns if c in cs.MRD]].sum(axis=1); rot = contrib[[c for c in W.columns if c in cs.ROT]].sum(axis=1)
tme = cs.tme_run(C[['TLT']].rename(columns={'TLT': 'VGLT'}), start='2025-01-01').reindex(R.index).fillna(0)
auct = cs.auct_run(C[['TLT']].rename(columns={'TLT': 'SPTL'}), start='2025-01-01', dates=pd.read_csv(os.path.join(H, 'auction_dates_30y.csv')).date.tolist()).reindex(R.index).fillna(0)
eng = (mrd + rot + tme + auct).loc['2025-01-01':]
eq = (1 + eng).cumprod(); dd = eq / eq.cummax() - 1
tr = dd.loc['2026'].idxmin(); pk = eq.loc[:tr].idxmax()
seg = slice(pk, tr)
out = {k: round(((1 + v.loc[seg]).prod() - 1) * 100, 1) for k, v in dict(MRD=mrd, ROT=rot, tme=tme, auct=auct, engine=eng).items()}
qq = round((C['QQQ'].loc[tr] / C['QQQ'].loc[pk] - 1) * 100, 1); iau = round((C['IAU'].loc[tr] / C['IAU'].loc[pk] - 1) * 100, 1); tlt = round((C['TLT'].loc[tr] / C['TLT'].loc[pk] - 1) * 100, 1)
avgw = Wl.loc[seg].mean().round(2).to_dict()
rec = eq.loc[tr:]; back = rec[rec >= eq.loc[pk]]
s = f"peak {pk.date()} -> trough {tr.date()} ({len(eng.loc[seg])} days): engine {out['engine']}% | MRD {out['MRD']}%, ROT {out['ROT']}%, tme {out['tme']}%, auct {out['auct']}% | QQQ {qq}%, IAU {iau}%, TLT {tlt}% | avg weights {avgw} | recovered: {back.index[0].date() if len(back) else 'not yet'} | DD now {dd.iloc[-1]*100:.1f}%"
print(s)
open(os.path.join(H, 'm4_dd2026.md'), 'w').write('# 2026 engine-core drawdown decomposition (17 Dec 2026, run N)\n\n' + __doc__ + '\n\n' + s + '\n')
