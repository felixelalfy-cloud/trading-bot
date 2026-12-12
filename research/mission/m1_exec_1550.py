"""MRD execution check: signal + entry at 15:50 NY (what the engine does) vs at the close (backtest). yfinance 5-min data, last ~60 days.
For each symbol-day: IBS/RSI2 with the 15:50 price and the high/low so far vs end-of-day values; agreement rate; and the
price gap 15:50 -> close (cost/benefit of entering 10 minutes early on signal days)."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2
import sys
CUT = sys.argv[1] if len(sys.argv) > 1 else '15:50'
out = []; rows = []
for s in ['QQQ', 'SMH', 'XLK']:
    m = yf.download(s, period='60d', interval='5m', auto_adjust=False, progress=False, prepost=False)
    m.columns = m.columns.get_level_values(0); m.index = m.index.tz_convert('America/New_York')
    d = yf.download(s, period='2y', auto_adjust=False, progress=False); d.columns = d.columns.get_level_values(0)
    d.index = pd.to_datetime(d.index).date
    for day, g in m.groupby(m.index.date):
        g = g[g.index.time < pd.Timestamp('16:00').time()]
        pre = g[g.index.time < pd.Timestamp(CUT).time()]
        if len(pre) < 70 or day not in d.index: continue
        hist = d.loc[[x for x in d.index if x < day], 'Close']
        if len(hist) < 200: continue
        p50 = float(pre.Close.iloc[-1]); hi50, lo50 = float(pre.High.max()), float(pre.Low.min())
        cl, hi, lo = float(d.at[day, 'Close']), float(d.at[day, 'High']), float(d.at[day, 'Low'])
        def sig(px, h, l):
            c = pd.concat([hist, pd.Series([px])], ignore_index=True)
            ibs = (px - l) / (h - l) if h > l else .5
            return (ibs < .3) or (rsi2(c).iloc[-1] < 20 and px > c.iloc[-200:].mean())
        s50, sc = sig(p50, hi50, lo50), sig(cl, hi, lo)
        rows.append(dict(sym=s, day=day, sig1550=s50, sigclose=sc, gap_bp=(cl / p50 - 1) * 1e4))
D = pd.DataFrame(rows)
agree = (D.sig1550 == D.sigclose).mean()
both = D[D.sig1550 & D.sigclose]; only50 = D[D.sig1550 & ~D.sigclose]; onlyc = D[~D.sig1550 & D.sigclose]
md = [f"# MRD: {CUT} signal vs close signal (last ~60 trading days, 5-min yfinance)\n",
      f"symbol-days: {len(D)}, agreement {agree:.0%}; signal at both: {len(both)}, only at 15:50: {len(only50)}, only at close: {len(onlyc)}",
      f"\nOn {CUT} signal days, close vs {CUT} price: mean {D[D.sig1550].gap_bp.mean():+.1f} bp (positive = entering early gained), median {D[D.sig1550].gap_bp.median():+.1f} bp, n {D.sig1550.sum()}",
      f"All days {CUT} -> close drift: mean {D.gap_bp.mean():+.1f} bp, sd {D.gap_bp.std():.1f} bp\n", D.groupby('sym')[['sig1550', 'sigclose']].sum().to_markdown()]
open(f'm1_exec_{CUT.replace(":", "")}.md', 'w').write("\n".join(md)); print("\n".join(md))
