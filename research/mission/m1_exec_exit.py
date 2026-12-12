"""MRD exits: the engine sells at ~15:50 on the first day the signal is off; backtest sells at the close.
Last ~60 days 5-min data: on exit days (signal on yesterday at the close, off today at the close), close vs 15:50 price.
Positive bp = the close was higher = selling at 15:50 lost vs backtest. Also all entry+exit combined."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2
rows = []
for s in ['QQQ', 'SMH', 'XLK']:
    m = yf.download(s, period='60d', interval='5m', auto_adjust=False, progress=False)
    m.columns = m.columns.get_level_values(0); m.index = m.index.tz_convert('America/New_York')
    d = yf.download(s, period='2y', auto_adjust=False, progress=False); d.columns = d.columns.get_level_values(0)
    c = d.Close; ibs = (c - d.Low) / (d.High - d.Low); on = (ibs < .3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))
    on.index = pd.to_datetime(on.index).date; c.index = on.index
    for day, g in m.groupby(m.index.date):
        pre = g[g.index.time < pd.Timestamp('15:50').time()]
        if len(pre) < 70 or day not in on.index: continue
        i = list(on.index).index(day)
        if i == 0: continue
        kind = 'entry' if (on.iloc[i] and not on.iloc[i-1]) else 'exit' if (on.iloc[i-1] and not on.iloc[i]) else None
        if not kind: continue
        bp = (c.iloc[i] / float(pre.Close.iloc[-1]) - 1) * 1e4
        rows.append(dict(sym=s, day=day, kind=kind, cost_bp=-bp if kind == 'entry' else bp))
D = pd.DataFrame(rows)
g = D.groupby('kind').cost_bp.agg(['size', 'mean', 'median', 'std']).round(1)
g['t'] = (g['mean'] / (g['std'] / g['size'] ** .5)).round(2)
md = ["# MRD 15:50 execution cost vs close, entries AND exits (last ~60 days)\n",
      "cost_bp > 0 = live 15:50 trade worse than the backtest close (entry: close was lower; exit: close was higher).\n", g.to_markdown()]
open('m1_exec_exit.md', 'w').write("\n".join(md)); print("\n".join(md))
