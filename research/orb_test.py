# TEST A - NQ opening range breakout. OR = 09:30-09:45 high/low (NY time).
# Entry at the close of the first 5-min bar closing outside the OR (bars 09:45-11:30), one
# trade per day. Exit at target, stop, or the 12:00 close. If stop and target are hit in the
# same bar, the stop counts (conservative). A gap through the stop fills at the bar's open.
# Skip days with OR width > 1.0% of price, and FOMC/CPI/NFP days. Cost 1 NQ point per round trip.
# 1-hour cross-check: OR = first RTH hour bar, entries on hourly closes until 13:00, exit 15:00 close
# (the 5-min windows can't be built from hourly bars - this is an adapted, rougher version).
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
import pandas as pd, numpy as np
from intraday_common import load, report, NEWS, COST_PTS, MNQ

OUT = "research/orb_results.txt"

def run_day(g, stop_mode, tgt_R, or_end, entry_last, exit_bar):
    """g: one day's bars (index = bar start). Times as 'HH:MM' strings of bar START."""
    t = g.index.strftime("%H:%M")
    orb = g[(t >= "09:30") & (t < or_end)]
    if orb.empty: return None
    hi, lo = orb.High.max(), orb.Low.min()
    if (hi - lo) / orb.Close.iloc[-1] * 100 > 1.0: return None
    win = g[(t >= or_end) & (t <= entry_last)]
    for k in range(len(win)):
        c = win.Close.iloc[k]
        side = 1 if c > hi else -1 if c < lo else 0
        if not side: continue
        stop = (lo if side == 1 else hi) if stop_mode == "other side" else (hi + lo) / 2
        risk = abs(c - stop)
        if risk <= 0: return None
        tgt = c + side * tgt_R * risk
        after = g[(g.index > win.index[k]) & (t <= exit_bar)]
        res = None
        for o, h, l in zip(after.Open, after.High, after.Low):
            if (side == 1 and l <= stop) or (side == -1 and h >= stop):
                fill = min(o, stop) if side == 1 else max(o, stop)
                res = side * (fill - c) / risk; break
            if (side == 1 and h >= tgt) or (side == -1 and l <= tgt): res = tgt_R; break
        if res is None:
            ex = after.Close.iloc[-1] if len(after) else c
            res = side * (ex - c) / risk
        net = res - COST_PTS / risk
        return dict(date=str(g.index[0].date()), side=side, R_net=net, usd=net * risk * MNQ)
    return None

def run(d, stop_mode, tgt_R, or_end, entry_last, exit_bar, min_bars):
    trades, days = [], []
    for day, g in d.groupby(d.index.date):
        ds = str(day)
        g = g.between_time("09:00", "16:00")
        if ds in NEWS or len(g) < min_bars or g.Volume.sum() == 0: continue
        days.append(ds)
        r = run_day(g, stop_mode, tgt_R, or_end, entry_last, exit_bar)
        if r: trades.append(r)
    return pd.DataFrame(trades), days

lines = []
d5 = load("5m", "60d")
lines += [f"NQ=F 5-min {d5.index[0].date()} to {d5.index[-1].date()}. Cost {COST_PTS} pt/RT, $ = 1 MNQ ($2/pt). "
          f"FOMC/CPI/NFP days skipped, OR > 1.0% skipped, max 1 trade/day.", ""]
for stop_mode in ("other side", "midpoint"):
    for tgt in (1.5, 2.0):
        tr, days = run(d5, stop_mode, tgt, "09:45", "11:25", "11:55", 60)  # bar start 11:25 closes 11:30
        lines += report(f"5m ORB stop={stop_mode} target={tgt}R", tr, days)

d1 = load("1h", "730d")
starts = sorted(set(d1.index.strftime("%M")))
or_bar = "09:30" if "30" in starts else "10:00"
or_end = "10:30" if or_bar == "09:30" else "11:00"
lines += ["=" * 80, f"1-HOUR CROSS-CHECK NQ=F {d1.index[0].date()} to {d1.index[-1].date()} (bars start at :{starts}). "
          f"OR = {or_bar} bar; entries on hourly closes until 13:00; exit at 15:00 close. Rough: stop/target order "
          f"inside an hour is unknown (stop assumed first).", ""]
for stop_mode in ("other side", "midpoint"):
    for tgt in (1.5, 2.0):
        tr, days = run(d1, stop_mode, tgt, or_end, "12:30" if or_bar == "09:30" else "12:00",
                       "14:30" if or_bar == "09:30" else "14:00", 5)
        lines += report(f"1h ORB stop={stop_mode} target={tgt}R", tr, days)
txt = "\n".join(lines); print(txt); open(OUT, "w").write(txt + "\n")
