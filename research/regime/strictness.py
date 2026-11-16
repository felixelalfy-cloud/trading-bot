"""16 Nov 2026 - How strict should the regime agent be?  (10.5 years NQ 1-min, 2015 - Jul 2025)
The agent's NEWS judgment cannot be backtested. What CAN be tested: the mechanical day types it will most often
call 'event' or 'stress', and what cutting TREND-A's size on those days would have done.
TREND-A = bot rule (9:30-10:30 move >= 0.40%, right side of VWAP, <= 2 VWAP crosses on 5-min, entry 10:30,
stop 0.25 x 10-day avg range, target 2R, out 15:35 NY), cost 1.5 pts per trade.
Triggers use only what is known BEFORE 10:30 NY.
Data: HuggingFace mdelcristo/NQ-F_1min_OHLCV_Parquet -> /home/claude/data/NQ_1min_<year>.parquet (UTC).
FOMC decision dates 2015-2023 typed from memory (scheduled meetings), 2024-25 from research/plan/news1h.py."""
import glob, numpy as np, pandas as pd
pd.set_option("display.width", 220)
x = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob("/home/claude/data/NQ_1min_*.parquet"))]).drop_duplicates("timestamp").set_index("timestamp").sort_index()
x.index = x.index.tz_localize("UTC").tz_convert("America/New_York")
FOMC = set("""2015-01-28 2015-03-18 2015-04-29 2015-06-17 2015-07-29 2015-09-17 2015-10-28 2015-12-16 2016-01-27 2016-03-16 2016-04-27 2016-06-15
2016-07-27 2016-09-21 2016-11-02 2016-12-14 2017-02-01 2017-03-15 2017-05-03 2017-06-14 2017-07-26 2017-09-20 2017-11-01 2017-12-13 2018-01-31
2018-03-21 2018-05-02 2018-06-13 2018-08-01 2018-09-26 2018-11-08 2018-12-19 2019-01-30 2019-03-20 2019-05-01 2019-06-19 2019-07-31 2019-09-18
2019-10-30 2019-12-11 2020-01-29 2020-04-29 2020-06-10 2020-07-29 2020-09-16 2020-11-05 2020-12-16 2021-01-27 2021-03-17 2021-04-28 2021-06-16
2021-07-28 2021-09-22 2021-11-03 2021-12-15 2022-01-26 2022-03-16 2022-05-04 2022-06-15 2022-07-27 2022-09-21 2022-11-02 2022-12-14 2023-02-01
2023-03-22 2023-05-03 2023-06-14 2023-07-26 2023-09-20 2023-11-01 2023-12-13 2024-01-31 2024-03-20 2024-05-01 2024-06-12 2024-07-31 2024-09-18
2024-11-07 2024-12-18 2025-01-29 2025-03-19 2025-05-07 2025-06-18""".split())
rth = x.between_time("09:30", "15:59")
b = rth.resample("5min", label="left", closed="left").agg({"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}).dropna()
days = {d: g for d, g in b.groupby(b.index.date) if len(g) >= 70}
D = sorted(days); rng = {d: days[d].high.max() - days[d].low.min() for d in D}; cl = {d: days[d].close.iloc[-1] for d in D}
pre = x.between_time("08:00", "08:35"); vol830 = {}
for d, g in pre.groupby(pre.index.date):
    a = g[g.index.strftime("%H:%M") == "08:30"].volume.sum(); m = g[g.index.strftime("%H:%M") < "08:30"].volume.mean()
    vol830[d] = a / m if m and m > 0 else np.nan
rows = []
for k, d in enumerate(D):
    if k < 11: continue
    g = days[d]; t = g.index.strftime("%H:%M"); atr = np.mean([rng[p] for p in D[k - 10:k]]); pc = cl[D[k - 1]]
    m = g[t < "10:30"]; o = m.open.iloc[0]; c = m.close.iloc[-1]
    tp = (m.high + m.low + m.close) / 3; v = m.volume.clip(lower=1); vw = (tp * v).cumsum() / v.cumsum()
    sg = [s for s in np.sign(m.close - vw) if s != 0]; crosses = sum(1 for a_, b_ in zip(sg, sg[1:]) if a_ != b_)
    mv = c / o - 1; above = c > vw.iloc[-1]
    side = 0 if crosses > 2 else (1 if (mv >= .004 and above) else (-1 if (mv <= -.004 and not above) else 0))
    R = np.nan
    if side:
        rest = g[(t >= "10:30") & (t <= "15:30")]; e = rest.open.iloc[0]; dist = .25 * atr; st, tg = e - side * dist, e + side * 2 * dist; R = None
        for _, r in rest.iterrows():
            if (side > 0 and r.low <= st) or (side < 0 and r.high >= st): R = -1.0; break
            if (side > 0 and r.high >= tg) or (side < 0 and r.low <= tg): R = 2.0; break
        if R is None: R = side * (rest.close.iloc[-1] - e) / dist
        R -= 1.5 / dist
    m35 = g[t < "10:05"]
    rows.append(dict(d=d, y=d.year, R=R, gap=abs(o / pc - 1), prev=abs(cl[D[k - 1]] / cl[D[k - 2]] - 1), prng=rng[D[k - 1]] / atr,
                     open35=(m35.high.max() - m35.low.min()) / atr, v830=vol830.get(d, np.nan), fomc=str(d) in FOMC, dow=d.weekday()))
df = pd.DataFrame(rows); T = df.dropna(subset=["R"]).copy(); T.to_pickle("/home/claude/work/trend_a_regime.pkl")
print(f"days {len(df)}, TREND-A trades {len(T)}, avg {T.R.mean():+.3f}R, total {T.R.sum():+.1f}R, years + {int((T.groupby('y').R.sum()>0).sum())}/{T.y.nunique()}")
def dd(s): c = s.cumsum(); return float((c - c.cummax()).min())
print(f"baseline max drawdown {dd(T.R):.1f}R\n")
TR = {"gap>=1.0%": T.gap >= .010, "gap>=1.5%": T.gap >= .015, "gap>=2.0%": T.gap >= .020, "prev|ret|>=2%": T.prev >= .02, "prev|ret|>=3%": T.prev >= .03,
      "prevRange>=1.5xATR": T.prng >= 1.5, "prevRange>=2xATR": T.prng >= 2.0, "open35>=0.6xATR": T.open35 >= .6, "open35>=0.8xATR": T.open35 >= .8,
      "8:30 data day": T.v830 >= 3, "FOMC decision day": T.fomc, "gap>=1.5% & prev>=2%": (T.gap >= .015) & (T.prev >= .02)}
out = []
for n, mk in TR.items():
    s = T[mk]; h1 = s[s.y <= 2020].R; h2 = s[s.y >= 2021].R
    row = dict(trigger=n, n=len(s), pct=round(100 * len(s) / len(T), 1), avgR=round(s.R.mean(), 3), h15_20=round(h1.mean(), 3) if len(h1) else np.nan,
               h21_25=round(h2.mean(), 3) if len(h2) else np.nan, yrs_neg=f"{int((s.groupby('y').R.sum()<0).sum())}/{s.y.nunique()}")
    for mult in (.5, .25, 0):
        adj = T.R.where(~mk, T.R * mult); row[f"dR_x{mult}"] = round(adj.sum() - T.R.sum(), 1); row[f"DD_x{mult}"] = round(dd(adj), 1)
    out.append(row)
res = pd.DataFrame(out); print(res.to_string(index=False))
res.to_csv("research/regime/strictness_results.csv", index=False)
print("\ndR = change in total R vs trading every signal at full size (negative = cutting size there LOST money). Baseline DD above.")
