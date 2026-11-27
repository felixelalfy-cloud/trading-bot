"""27 Nov 2026 - MOVER rule (tools/mover_scan.py) on as much history as Alpaca gives: 5-min SIP bars, 155 stocks.
Usage: python research/mover/long_bt.py fetch  START END   (needs ALPACA_KEY/SECRET; caches data/*.parquet)
       python research/mover/long_bt.py test                (all variants, periods, writes results.md)
Caveat: universe = today's liquid names (survivorship bias: winners like PLTR/APP are in it)."""
import os, sys, glob, json, time
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tools"))
os.environ.setdefault("ALPACA_KEY", "x"); os.environ.setdefault("ALPACA_SECRET", "x")
import claude_bot as cb, mover_scan as ms
DATA = os.environ.get("MOVER_DATA", os.path.join(HERE, "data")); NY = "America/New_York"


def fetch(start, end):
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
    from alpaca.data.enums import DataFeed, Adjustment
    dc = StockHistoricalDataClient(os.environ["ALPACA_KEY"], os.environ["ALPACA_SECRET"])
    os.makedirs(DATA, exist_ok=True); syms = ms.universe()
    for i in range(0, len(syms), 10):
        ch = [s.replace("-", ".") for s in syms[i:i + 10]]
        for tf, tag in ((TimeFrame(5, TimeFrameUnit.Minute), "5m"), (TimeFrame.Day, "1d")):
            for a in range(3):
                try:
                    df = dc.get_stock_bars(StockBarsRequest(symbol_or_symbols=ch, timeframe=tf, start=pd.Timestamp(start, tz="UTC"),
                                           end=pd.Timestamp(end, tz="UTC"), feed=DataFeed.SIP, adjustment=Adjustment.ALL)).df
                    break
                except Exception as e:
                    print("retry", ch[0], tag, e); time.sleep(10)
            else:
                continue
            for s in df.index.get_level_values(0).unique():
                x = df.xs(s, level=0)[["open", "high", "low", "close", "volume"]]
                x.index = x.index.tz_convert(NY)
                if tag == "5m":
                    x = x.between_time("09:30", "15:55")
                x.to_parquet(os.path.join(DATA, f"{s.replace('.', '-')}_{tag}.parquet"))
        print(f"{i + 10}/{len(syms)} fetched", flush=True)


def load(src="alpaca"):
    B, DL = {}, {}
    if src == "alpaca":
        files = [(f, f.replace("_5m", "_1d")) for f in glob.glob(os.path.join(DATA, "*_5m.parquet"))]
    else:  # yfinance cache used for the local cross-check
        d = os.environ["YF_DATA"]; files = [(f, f[:-8] + "_d.parquet") for f in glob.glob(d + "/*.parquet") if not f.endswith("_d.parquet")]
    for fi, fd in files:
        if not os.path.exists(fd): continue
        s = os.path.basename(fi).split("_")[0] if src == "alpaca" else os.path.basename(fi)[:-8]
        x = pd.read_parquet(fi); x.columns = [c.lower() for c in x.columns]
        if x.index.tz is None: x.index = x.index.tz_localize("UTC")
        x.index = x.index.tz_convert(NY)
        B[s] = {d: g for d, g in x.groupby(x.index.date)}
        dd = pd.read_parquet(fd); dd.columns = [c.lower() for c in dd.columns]
        dd.index = (dd.index.tz_convert(NY) if getattr(dd.index, "tz", None) is not None else pd.to_datetime(dd.index)).date
        tr = pd.concat([dd.high - dd.low, (dd.high - dd.close.shift()).abs(), (dd.low - dd.close.shift()).abs()], axis=1).max(axis=1)
        DL[s] = pd.DataFrame({"prev_close": dd.close.shift(1), "atr": tr.rolling(14).mean().shift(1), "avg_vol": dd.volume.rolling(20).mean().shift(1)}, index=dd.index)
    days = sorted({d for s in B for d in B[s]})
    return B, DL, days


def backtest(B, DL, days, slots=("09:55", "11:55"), maxn=6, side="with", flat="15:35", slip=0.0002, manage=True,
             min_move=None, min_rvol=None, mkt_filter=False, risk_mult=None):
    old = (ms.MIN_MOVE, ms.MIN_RVOL)
    if min_move is not None: ms.MIN_MOVE = min_move
    if min_rvol is not None: ms.MIN_RVOL = min_rvol
    out = []
    try:
        for day in days:
            intra = {s: B[s][day] for s in B if day in B[s]}
            daily = {s: DL[s].loc[day].to_dict() for s in intra if day in DL[s].index and not DL[s].loc[day].isna().any()}
            used = []
            for T in slots:
                if len(used) >= maxn: break
                cands = [c for c in ms.candidates(intra, daily, T) if c["symbol"] not in used]
                for c in cands[: maxn - len(used)]:
                    s = c["symbol"]; used.append(s)
                    long = c["side"] == "buy"
                    if side == "against": long = not long
                    e, stop0 = c["px"], c["stop"]
                    if side == "against": stop0 = e + (e - c["stop"])
                    R = abs(e - stop0); st, tgt, pk, r = stop0, (e + 2 * R if long else e - 2 * R), e, None
                    post = intra[s][intra[s].index.strftime("%H:%M") >= T]
                    for ts, x in post.iterrows():
                        if ts.strftime("%H:%M") >= flat: r = ((x.open - e) if long else (e - x.open)) / R; break
                        if (long and x.low <= st) or (not long and x.high >= st): r = ((st - e) if long else (e - st)) / R; break
                        if (long and x.high >= tgt) or (not long and x.low <= tgt): r = abs(tgt - e) / R; break
                        pk = max(pk, x.high) if long else min(pk, x.low)
                        if manage:
                            ns, nt = cb.manage_levels(long, e, stop0, pk, st)
                            if ns: st = ns
                            if nt: tgt = max(tgt, nt) if long else min(tgt, nt)
                    if r is None and len(post): x = post.iloc[-1]; r = ((x.close - e) if long else (e - x.close)) / R
                    if r is not None:
                        out.append(dict(day=day, T=T, sym=s, long=long, move=c["move"], rvol=c["rvol"], R=r - 2 * slip * e / R))
    finally:
        ms.MIN_MOVE, ms.MIN_RVOL = old
    return pd.DataFrame(out)


def stats(t):
    if t.empty: return dict(n=0)
    d = t.groupby("day").R.sum(); n = len(t)
    eq = d.cumsum(); dd = (eq - eq.cummax()).min()
    return dict(n=n, per_day=round(n / max(1, len(d)), 1), avgR=round(t.R.mean(), 3), t=round(t.R.mean() / (t.R.std() / np.sqrt(n)), 2),
                totalR=round(t.R.sum(), 1), win_days=round((d > 0).mean() * 100), maxDD_R=round(dd, 1), best=round(d.max(), 1), worst=round(d.min(), 1))


def main_test():
    B, DL, days = load(); days = [d for d in days if d >= days[0] + pd.Timedelta(days=30)]
    lines = [f"# MOVER rule long backtest\n\n{len(B)} stocks, {days[0]} .. {days[-1]} ({len(days)} days), Alpaca SIP 5-min, 0.02% slippage/side.\n"
             "Survivorship caveat: universe = today's liquid names.\n"]
    base = backtest(B, DL, days); base.to_csv(os.path.join(HERE, "base_trades.csv.gz"), index=False)
    def row(name, t): s = stats(t); lines.append(f"| {name} | " + " | ".join(str(s.get(k, '')) for k in ("n", "per_day", "avgR", "t", "totalR", "win_days", "maxDD_R", "best", "worst")) + " |")
    hdr = "| variant | n | /day | avgR | t | totalR | win days % | maxDD R | best day | worst day |\n|---|---|---|---|---|---|---|---|---|---|"
    lines += ["## Base by period", hdr]
    row("ALL", base)
    for (a, b) in [(None, "2025-06-30"), ("2025-07-01", None)]:
        sub = base[(base.day >= pd.Timestamp(a).date() if a else True) & (base.day <= pd.Timestamp(b).date() if b else True)]
        row(f"{a or 'start'}..{b or 'end'}", sub)
    base["q"] = pd.to_datetime(base.day).dt.to_period("Q")
    for q, sub in base.groupby("q"): row(str(q), sub)
    lines += ["", "long vs short:", hdr]
    row("longs", base[base.long]); row("shorts", base[~base.long])
    lines += ["", "## Variants (whole period)", hdr]
    V = [("fade (against the move)", dict(side="against")), ("4 slots 9:55-12:55", dict(slots=ms.SLOTS)), ("9:55 only", dict(slots=("09:55",))),
         ("max 3/day", dict(maxn=3)), ("max 10/day", dict(maxn=10)), ("min move 3%", dict(min_move=0.03)), ("min move 6%", dict(min_move=0.06)),
         ("rvol >= 3", dict(min_rvol=3.0)), ("rvol >= 1", dict(min_rvol=1.0)), ("no winner management", dict(manage=False)), ("flat 12:00", dict(flat="12:00"))]
    for name, kw in V: row(name, backtest(B, DL, days, **kw))
    open(os.path.join(HERE, "results.md"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))


if __name__ == "__main__":
    if sys.argv[1] == "fetch": fetch(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == "test": main_test()
    elif sys.argv[1] == "check":   # local cross-check on the yfinance cache
        B, DL, days = load("yf"); bt = pd.read_csv(sys.argv[2]); keep = sorted(pd.to_datetime(bt.day).dt.date.unique())
        t = backtest(B, DL, keep); print(stats(t), "| reference:", len(bt), round(bt.R.mean(), 3))
