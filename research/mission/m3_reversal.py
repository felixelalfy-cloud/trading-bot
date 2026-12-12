"""12 Dec 2026 (worker) path 6: short-term reversal on large caps. Fixed in advance:
every Friday close buy the 10 worst 5-day performers of the universe, equal weight, hold 1 week, short SPY 1:1 (beta-hedged ~1).
Universe = 107 live PEAD stocks + 246 others (current names -> survivorship bias FAVOURS this test: losers that later died are missing).
Cost 0.03%/side on the long book + 0.03%/side SPY. Also variant: only when SPY > SMA200; and 20 worst."""
import json, os, numpy as np, pandas as pd, yfinance as yf
from lib import stats, alpha
U = json.load(open('../brute/live_tomorrow.json'))['strategies'][2]['symbols']
W = pd.read_csv('pead_events_wide.csv', usecols=['sym'])['sym'].unique().tolist()
syms = sorted(set(U) | set(W))
pk = '/tmp/claude-0/rev_px.pkl'
if os.path.exists(pk): C = pd.read_pickle(pk)
else:
    C = yf.download(syms + ['SPY', 'QQQ'], start='2004-01-01', auto_adjust=True, progress=False, threads=True)['Close']; C.to_pickle(pk)
R = C.pct_change(); spy = R['SPY']
fri = C.index[C.index.to_series().dt.dayofweek == 4]
stk = [s for s in syms if s in C.columns]
r5 = C[stk] / C[stk].shift(5) - 1
def run(n=10, trend=False, hedge=True, cost=0.0003):
    out = pd.Series(0.0, index=C.index)
    sma = C['SPY'].rolling(200).mean()
    for i in range(len(fri) - 1):
        d, nx = fri[i], fri[i + 1]
        if trend and not C.at[d, 'SPY'] > sma.at[d]: continue
        x = r5.loc[d].dropna()
        x = x[C.loc[:d, x.index].iloc[-60:].notna().all()]            # listed >= 60 days
        if len(x) < 50: continue
        pick = x.nsmallest(n).index
        seg = R.loc[d:nx].iloc[1:]
        long = seg[pick].mean(axis=1).fillna(0)
        r = long - (seg['SPY'] if hedge else 0)
        r.iloc[0] -= 2 * cost if hedge else cost; r.iloc[-1] -= 2 * cost if hedge else cost
        out.loc[r.index] = r.values
    return out
rows = []
for nm, kw in [('worst10 hedged', {}), ('worst20 hedged', {'n': 20}), ('worst10 hedged, SPY>SMA200 only', {'trend': True}),
               ('worst10 unhedged', {'hedge': False}), ('worst10 hedged, cost 0', {'cost': 0})]:
    r = run(**kw)
    for per, a, b in [('2005-15', '2005', '2015'), ('2016-26', '2016', '2026')]:
        x = r.loc[a:b]; rows.append(dict(name=nm, period=per, **stats(x), **alpha(x, R['QQQ'].loc[a:b])))
r = run(); yr = r.loc['2005':].groupby(r.loc['2005':].index.year).apply(lambda z: (1 + z).prod() - 1).mul(100).round(1)
md = ["# Path 6: weekly short-term reversal (worst 5-day losers, 1-week hold)\n",
      f"Universe {len(stk)} current US large/mid caps (survivorship bias in favour of the test). Cost 0.03%/side.\n",
      pd.DataFrame(rows).to_markdown(index=False), "\n## Per year % (worst10 hedged)\n", yr.to_frame('ret').T.to_markdown()]
open('m3_reversal.md', 'w').write("\n".join(md)); print("\n".join(md))
