"""17 Dec 2026 (worker, run N): live PEAD rule with the ENGINE's own data source (Yahoo surprises + real opens) on pead + peadw names,
2014-26 (Yahoo gives ~40 quarters). Rule: reaction day (pead.reaction_day), gap = open / prev close - 1 >= 5%, held = close >= open,
surprise > 0, entry at the close, 40 trading days, excess vs SPY, 0.20% round trip, t clustered by month. Groups: A gap >= 10%;
B gap 5-10% & surprise >= 10% (strong by surprise only); W gap 5-10% & surprise < 10% (weak, now off). Pre-registration for the
forward check: if A >> B again, 'strong = gap >= 10%' is the candidate rule."""
import os, sys, json, warnings, numpy as np, pandas as pd, yfinance as yf
from concurrent.futures import ThreadPoolExecutor
warnings.filterwarnings('ignore')
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(H)); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import pead
cfg = json.load(open(os.path.join(ROOT, 'research/brute/live_tomorrow.json')))
lists = {st['id']: st['symbols'] for st in cfg['strategies'] if st['kind'] == 'pead'}
syms = sorted({s for v in lists.values() for s in v})
cache = '/tmp/claude-0/yahoo_earn.pkl'
if os.path.exists(cache): Y = pd.read_pickle(cache)
else:
    def one(s):
        try:
            e = yf.Ticker(s).get_earnings_dates(limit=48)
            return [(s, pd.Timestamp(ts), r.get('Surprise(%)')) for ts, r in e.iterrows()] if e is not None else []
        except Exception: return []
    with ThreadPoolExecutor(6) as ex: Y = pd.DataFrame([x for rs in ex.map(one, syms) for x in rs], columns=['sym', 'ts', 'sp'])
    Y.to_pickle(cache)
Y = Y.dropna(subset=['sp'])
P = yf.download(syms + ['SPY'], start='2013-06-01', end='2026-12-17', auto_adjust=True, progress=False)
O, C = P['Open'], P['Close']; days = list(C.index.date); spy = C['SPY']
rows = []
for r in Y.itertuples():
    if r.sym not in C.columns: continue
    ts = r.ts.tz_convert('America/New_York') if r.ts.tzinfo else r.ts.tz_localize('America/New_York')
    rd = pead.reaction_day(ts.to_pydatetime(), days)
    if rd is None: continue
    i = days.index(rd)
    if i < 1 or i + 40 >= len(days): continue
    o, c, pc = O[r.sym].iloc[i], C[r.sym].iloc[i], C[r.sym].iloc[i - 1]
    if not (o == o and c == c and pc == pc) or pc <= 0: continue
    gap = o / pc - 1
    if gap < 0.05 or c < o or not (r.sp > 0): continue
    ex = C[r.sym].iloc[i + 40] / c - 1 - (spy.iloc[i + 40] / spy.iloc[i] - 1) - 0.002
    grp = 'A gap>=10%' if gap >= 0.10 else ('B gap5-10 sp>=10' if r.sp >= 10 else 'W weak')
    rows.append(dict(sym=r.sym, d=pd.Timestamp(rd), gap=gap, sp=r.sp, grp=grp, lst='pead' if r.sym in lists['pead'] else 'peadw', ex=ex))
X = pd.DataFrame(rows).dropna(subset=['ex']); X['m'] = X.d.dt.to_period('M')
out = []
for per, a, b in [('2014-18', '2014', '2018'), ('2019-26', '2019', '2026'), ('2022-26', '2022', '2026')]:
    x = X[(X.d >= a) & (X.d <= b + '-12-31')]
    for lst in ['pead', 'peadw', 'both']:
        for g_ in ['A gap>=10%', 'B gap5-10 sp>=10', 'W weak']:
            y = x[(x.grp == g_) & ((x.lst == lst) if lst != 'both' else True)]
            if len(y) < 8: out.append(dict(period=per, list=lst, group=g_, n=len(y))); continue
            mm = y.groupby('m').ex.mean()
            out.append(dict(period=per, list=lst, group=g_, n=len(y), net_pct=round(y.ex.mean() * 100, 2), median_pct=round(y.ex.median() * 100, 2),
                            t=round(mm.mean() / mm.std() * len(mm) ** .5, 2) if len(mm) > 2 else None))
T = pd.DataFrame(out); print(T.to_string())
open(os.path.join(H, 'pead_yahoo_groups.md'), 'w').write('# PEAD groups with the engine data source (17 Dec 2026, run N)\n\n' + __doc__ + '\n\nYahoo rows: ' + str(len(Y))
    + ', trades: ' + str(len(X)) + '\n\n' + T.to_markdown(index=False) + '\n')
