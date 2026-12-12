import json, sys, collections, yfinance as yf, pandas as pd
from concurrent.futures import ThreadPoolExecutor
cfg = json.load(open('research/brute/live_tomorrow.json'))
syms = sorted({s for st in cfg['strategies'] if st['kind'] == 'pead' for s in st['symbols']})
print(len(syms))
def one(s):
    try:
        e = yf.Ticker(s).get_earnings_dates(limit=12)
        return s, [pd.Timestamp(t).tz_convert('America/New_York') for t in e.index]
    except Exception as ex: return s, None
res = list(ThreadPoolExecutor(8).map(one, syms))
H = collections.Counter(); zero = []; fail = 0
for s, ts in res:
    if ts is None: fail += 1; continue
    for t in ts:
        if t.date() > pd.Timestamp('2026-12-12').date(): continue
        H[(t.hour, t.minute)] += 1
        if t.hour == 0: zero.append((s, t.date()))
print('fail', fail); print(sorted(H.items()))
print('midnight', len(zero), zero[:20])
