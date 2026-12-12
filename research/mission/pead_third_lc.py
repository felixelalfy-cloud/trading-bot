"""12 Dec 2026 pm (worker): THIRD sample for the PEAD strong rule: the ~47 high-volatility names of tools/mover_universe.txt
that are in neither PEAD list (never used to build or tune the rule). Earnings dates + surprise from yfinance, daily prices
from yfinance. Live rule (gap >= 5%, close > open, beat), strong = gap >= 10% or surprise >= 10%; 40d excess vs SPY minus the
any-day baseline of the same names. Pass = strong edge > 0 with t >= 2, or a written reason."""
import sys, os, json, numpy as np, pandas as pd, yfinance as yf
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, "../../tools"))
import pead
cfg = json.load(open(os.path.join(here, "../brute/live_tomorrow.json"))); have = {x for s in cfg["strategies"] for x in s["symbols"]}
U = [l.strip() for l in open(os.path.join(here, "pead_third_lc_names.txt")) if l.strip()]
U = [x for x in U if x not in have]
def one(s):
    try: return s, yf.Ticker(s).get_earnings_dates(limit=100)
    except Exception: return s, None
with ThreadPoolExecutor(8) as ex: ED = dict(ex.map(one, U))
px = yf.download(U + ["SPY"], start="2010-01-01", end="2026-12-12", auto_adjust=True, progress=False)
O, C = px["Open"], px["Close"]; days = list(C.index.date)
f40 = C.shift(-40) / C - 1; exr = f40.sub(f40["SPY"], axis=0) * 100
ev = []
for s, e in ED.items():
    if e is None or s not in C.columns: continue
    for ts, r in e.iterrows():
        sp = r.get("Surprise(%)")
        if not (sp == sp) or sp is None: continue
        ts = pd.Timestamp(ts); ts = ts.tz_convert("America/New_York") if ts.tzinfo else ts.tz_localize("America/New_York")
        rd = pead.reaction_day(ts.to_pydatetime(), days)
        if rd is None: continue
        i = days.index(rd)
        if i == 0 or i + 40 >= len(days): continue
        o, c, pc = O[s].iloc[i], C[s].iloc[i], C[s].iloc[i - 1]
        if not (o == o and c == c and pc == pc): continue
        gap = o / pc - 1
        if gap >= 0.05 and c > o and sp > 0:
            ev.append(dict(sym=s, day=pd.Timestamp(rd), gap=gap * 100, sp=sp, strong=gap >= 0.10 or sp >= 10, x40=exr[s].iloc[i] - 0.1))
E = pd.DataFrame(ev)
base = np.nanmean(exr.loc["2010":"2026", [s for s in U if s in exr.columns]].values)
rows = []
for k, g in [("all", E), ("strong", E[E.strong]), ("weak", E[~E.strong])]:
    w = g.groupby(g.day.dt.to_period("W")).x40.mean() - base
    rows.append(dict(events=k, n=len(g), names=g.sym.nunique(), first=str(g.day.min().date()) if len(g) else "", x40=round(g.x40.mean(), 2),
                     baseline=round(base, 2), edge=round(g.x40.mean() - base, 2), median=round(g.x40.median() - base, 2),
                     clustered_t=round(w.mean() / w.std() * np.sqrt(len(w)), 2) if len(w) > 2 else None))
T = pd.DataFrame(rows)
md = [f"# PEAD third sample: {len(U)} mid/large caps (hand list, incl. weak/merged names) never used for the rule (12 Dec 2026 pm, worker)", "",
      f"Names with earnings data: {sum(1 for v in ED.values() if v is not None)}. Events 2010-26 (yfinance history).", "", T.to_markdown(index=False)]
open(os.path.join(here, "pead_third_lc.md"), "w").write("\n".join(md)); print("\n".join(md))
E.to_csv(os.path.join(here, "pead_third_lc_events.csv"), index=False)
