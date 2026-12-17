"""17 Dec 2026 (worker, run N): MRD dip-buys held over a mega-cap EARNINGS reaction day (AAPL MSFT NVDA AMZN GOOGL META AVGO; Yahoo
timestamps from the pead_yahoo_groups cache, reaction day via tools/pead.reaction_day). MRD signal (live rule proxy: IBS < 0.3 or RSI2 < 20,
close > SMA200) on QQQ/SMH/XLK; next-day return split by 'next day is a mega-cap reaction day' vs not. A big gap in either group
would suggest skipping or doubling such entries. Periods 2014-19 / 2020-26."""
import os, sys, numpy as np, pandas as pd, yfinance as yf
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(H)), 'tools'))
import pead
from lib import rsi2
Y = pd.read_pickle('/tmp/claude-0/yahoo_earn.pkl')
MEGA = ['AAPL', 'MSFT', 'NVDA', 'AMZN', 'GOOGL', 'META', 'AVGO']
px = yf.download(['QQQ', 'SMH', 'XLK'], start='2013-01-01', end='2026-12-17', auto_adjust=False, progress=False)
days = list(px.index.date)
rd = set()
for r in Y[Y.sym.isin(MEGA)].itertuples():
    ts = r.ts.tz_convert('America/New_York') if r.ts.tzinfo else r.ts.tz_localize('America/New_York')
    d = pead.reaction_day(ts.to_pydatetime(), days)
    if d: rd.add(pd.Timestamp(d))
print('mega-cap reaction days', len(rd))
rows = []
for s in ['QQQ', 'SMH', 'XLK']:
    C, Hh, L = px['Close'][s], px['High'][s], px['Low'][s]; A = px['Adj Close'][s]
    sig = (((C - L) / (Hh - L) < 0.3) | (rsi2(C) < 20)) & (C > C.rolling(200).mean())
    nxt = A.pct_change().shift(-1); nd = pd.Series(C.index, index=C.index).shift(-1)
    df = pd.DataFrame(dict(sig=sig, nxt=nxt, earn=nd.isin(rd))).dropna()
    df = df[df.sig]
    for per, a, b in [('2014-19', '2014', '2019'), ('2020-26', '2020', '2026')]:
        x = df.loc[a:b]
        for lab, m in [('next day = mega earnings', x.earn), ('other', ~x.earn)]:
            y = x[m].nxt
            rows.append(dict(sym=s, period=per, group=lab, n=len(y), next_bp=round(y.mean() * 1e4, 1), t=round(y.mean() / y.std() * len(y) ** .5, 2) if len(y) > 2 else None))
T = pd.DataFrame(rows); print(T.to_string())
open(os.path.join(H, 'm3_mrd_megacap_earn.md'), 'w').write('# MRD over mega-cap earnings reaction days (17 Dec 2026, run N)\n\n' + __doc__ + '\n\n' + T.to_markdown(index=False) + '\n')
