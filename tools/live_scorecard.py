"""Nightly LIVE scorecard (paper) - night worker, 18 Nov 2026.

1. Every Claude-bot trade placed (logs/claude_*.md 'PLACED' lines), re-scored on real 5-min prices (yfinance):
   entry at the next 5-min bar after placement (stop entries need the level to trade), exit at stop / target /
   15:35 NY, whatever comes first (stop first if both in one bar = conservative). Result in R and $ (planned risk).
   Real fills differ a bit (slippage, winner management from 17 Nov); real daily P&L is in state/claude_daily.json.
2. Every skipped idea in ideas/shadow.csv, scored the same way -> did skipping save or cost money?
Writes logs/live_scorecard.md and logs/shadow_score.md.
"""
import csv, glob, os, re, sys
from datetime import datetime, time, timedelta
import pandas as pd
import yfinance as yf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLOSE = time(15, 35)
HALF_DAYS = {"2026-11-27", "2026-12-24", "2027-11-26", "2028-07-03", "2028-11-24"}   # 17 Dec: 24 Dec 2027 = holiday (NYSE)   # 28 Nov 2026: bot flattens 12:35 NY on 13:00-close days


def close_for(day):
    return time(12, 35) if day in HALF_DAYS else CLOSE
HDR = re.compile(r"=== Claude bot \| (\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}) NY ===")
PL = re.compile(r"\[(\S+) (\S+)\] PLACED (LONG|SHORT) (\d+) sh, (market|stop|limit) entry ~([\d.]+), stop ([\d.]+), target ([\d.]+), risk ~\$(\d+)\s+\((.*)\)")
_cache = {}


def bars(sym, day):
    k = (sym, day)
    if k not in _cache:
        d0 = datetime.strptime(day, "%Y-%m-%d")
        df = yf.download(sym, start=d0, end=d0 + timedelta(days=1), interval="5m", progress=False, auto_adjust=False)
        if df is not None and len(df):
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)
            df.index = df.index.tz_convert("America/New_York")
        _cache[k] = df
    return _cache[k]


def score(sym, day, t_place, long, kind, entry, stop, target):
    """-> (R, note) or (None, why)."""
    df = bars(sym, day)
    if df is None or not len(df):
        return None, "no data"
    hh, mm = map(int, t_place.split(":"))
    start = datetime.strptime(day, "%Y-%m-%d").replace(hour=hh, minute=mm)
    df = df[(df.index.tz_localize(None) >= start + timedelta(minutes=5 - start.minute % 5 if start.minute % 5 else 5))
            & (df.index.time < close_for(day))]
    if not len(df):
        return None, "placed after close-out"
    risk = abs(entry - stop)
    filled = kind == "market"
    if filled:
        entry = float(df.iloc[0]["Open"])
    for _, b in df.iterrows():
        hi, lo = float(b["High"]), float(b["Low"])
        if not filled:
            if (long and hi >= entry) or ((not long) and lo <= entry):
                filled = True
            else:
                continue
        if long:
            if lo <= stop:
                return (stop - entry) / risk, "stop"
            if hi >= target:
                return (target - entry) / risk, "target"
        else:
            if hi >= stop:
                return (entry - stop) / risk, "stop"
            if lo <= target:
                return (entry - target) / risk, "target"
    if not filled:
        return 0.0, "never filled"
    last = float(df.iloc[-1]["Close"])
    return ((last - entry) if long else (entry - last)) / risk, close_for(day).strftime("%H:%M")


def tag_of(why, idea_id):
    if idea_id == "plana":
        return "TREND-A"
    m = re.match(r"\[([^\]]+)\]", why)
    t = m.group(1) if m else "?"
    return {"news-momentum": "news"}.get(t, t)


def placed_trades():
    rows, seen = [], set()
    for fn in sorted(glob.glob(os.path.join(ROOT, "logs", "claude_*.md"))):
        day = t = None
        for line in open(fn):
            h = HDR.search(line)
            if h:
                day, t = h.group(1), h.group(2)
                continue
            m = PL.search(line)
            if not m or day is None:
                continue
            iid, sym, side, qty, kind, e, s, tg, risk, why = m.groups()
            key = (day, iid, sym)
            if key in seen:
                continue
            seen.add(key)
            rows.append(dict(day=day, t=t, id=iid, sym=sym, long=side == "LONG", kind=kind, entry=float(e),
                             stop=float(s), target=float(tg), risk=float(risk), tag=tag_of(why, iid)))
    return rows


def table(df, keys):
    g = df.groupby(keys).agg(n=("R", "size"), R=("R", "sum"), usd=("usd", "sum"), win=("R", lambda x: (x > 0).mean()))
    return g


def main():
    rows = placed_trades()
    for r in rows:
        R, note = score(r["sym"], r["day"], r["t"], r["long"], r["kind"], r["entry"], r["stop"], r["target"])
        r["R"], r["note"] = (R if R is not None else 0.0), note
        r["usd"] = round(r["R"] * r["risk"], 0)
    df = pd.DataFrame(rows)
    days = sorted(df.day.unique())
    all_days = sorted(set(pd.bdate_range(end=datetime.now(), periods=20).strftime("%Y-%m-%d")))
    cut20 = all_days[0]
    df["window"] = ["last 20d" if d >= cut20 else "before" for d in df.day]
    out = ["# Live scorecard (paper, Claude bot)", "",
           f"_Updated {datetime.utcnow():%Y-%m-%d %H:%M} UTC by tools/live_scorecard.py. Trades re-scored on yfinance 5-min prices "
           "(entry next bar, exit stop/target/15:35, original 2R targets). Planned risk in $, not real fills._", "",
           "## By setup tag", "", "| Tag | Trades | Total R | Avg R | Win % | $ (planned risk) | Last 20d R | Before R |", "|---|---|---|---|---|---|---|---|"]
    for tag, g in df.groupby("tag"):
        l20 = g[g.window == "last 20d"].R.sum(); bef = g[g.window == "before"].R.sum()
        out.append(f"| {tag} | {len(g)} | {g.R.sum():+.2f} | {g.R.mean():+.2f} | {100*(g.R>0).mean():.0f}% | {g.usd.sum():+,.0f} | {l20:+.2f} | {bef:+.2f} |")
    out.append(f"| **all** | {len(df)} | {df.R.sum():+.2f} | {df.R.mean():+.2f} | {100*(df.R>0).mean():.0f}% | {df.usd.sum():+,.0f} | | |")
    try:
        import json
        daily = json.load(open(os.path.join(ROOT, "state", "claude_daily.json")))
        real20 = sum(v for k, v in daily.items() if k >= cut20)
        out += ["", f"Real Claude-bot P&L (state/claude_daily.json), last 20 trading days: **${real20:+,.0f}**."]
    except Exception:
        pass
    out += ["", "## Trade list", "", "| Day | Time | Tag | Symbol | Side | R | $ | Exit |", "|---|---|---|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: (r["day"], r["t"])):
        out.append(f"| {r['day']} | {r['t']} | {r['tag']} | {r['sym']} | {'L' if r['long'] else 'S'} | {r['R']:+.2f} | {r['usd']:+,.0f} | {r['note']} |")
    open(os.path.join(ROOT, "logs", "live_scorecard.md"), "w").write("\n".join(out) + "\n")

    # ---- shadow ----
    sh = []
    p = os.path.join(ROOT, "ideas", "shadow.csv")
    if os.path.exists(p):
        for r in csv.DictReader(open(p)):
            long = r["side"].lower() in ("buy", "long")
            try:
                lv = [float(r[k]) for k in ("entry", "stop", "target")]
            except (TypeError, ValueError):
                sh.append(dict(r, R=None, note="no levels")); continue
            sym = {"NQ": "NQ=F", "MNQ": "NQ=F", "ES": "ES=F"}.get(r["symbol"], r["symbol"])
            kind = "stop" if sym.endswith("=F") else "market"  # NQ ideas are stop-entry levels
            R, note = score(sym, r["date"], r["time_ny"], long, kind, *lv)
            sh.append(dict(r, R=R, note=note))
    o = ["# Shadow score (skipped ideas, paper)", "",
         f"_Updated {datetime.utcnow():%Y-%m-%d %H:%M} UTC by tools/live_scorecard.py. Positive R = skipping COST money; negative = skipping SAVED money._", ""]
    scored = [s for s in sh if s["R"] is not None]
    tot = sum(s["R"] for s in scored)
    o += [f"Ideas: {len(sh)}, scored {len(scored)}, total {tot:+.2f}R -> skipping {'cost' if tot > 0 else 'saved'} {abs(tot):.2f}R.", "",
          "| Day | Time | Symbol | Side | Tag | R | Exit | Why skipped |", "|---|---|---|---|---|---|---|---|"]
    for s in sh:
        Rs = f"{s['R']:+.2f}" if s["R"] is not None else "-"
        o.append(f"| {s['date']} | {s['time_ny']} | {s['symbol']} | {s['side']} | {s['tag']} | {Rs} | {s['note']} | {s['why_skipped'][:80]} |")
    open(os.path.join(ROOT, "logs", "shadow_score.md"), "w").write("\n".join(o) + "\n")
    print("\n".join(out[:20])); print("\n".join(o))


if __name__ == "__main__":
    main()
