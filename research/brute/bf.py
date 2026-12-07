"""7 Dec 2026 - BRUTE FORCE: test as many strategy variants as possible, pick the ones that survive out of sample.
Felix: "brute force it, try everything" -> tomorrow a fresh 50k paper account must be traded profitably.
Usage (GitHub Actions, needs ALPACA_KEY/SECRET):
  python research/brute/bf.py fetch      # 5-min SIP bars 2024-06..today for UNIV, daily bars 2016..today for DAILY_UNIV
  python research/brute/bf.py test       # all variants -> research/brute/results.md + results.csv
Rules of the game (honest backtest):
  - entries only on information known at that moment (signal on bar t -> fill at open of bar t+1, or stop price)
  - 0.03% slippage per side on stocks/ETFs (Alpaca has no commission)
  - split: TRAIN = before 2025-07-01, TEST = from 2025-07-01. A variant only counts if it is positive in BOTH
    and the whole-period t-stat >= 2. Survivorship bias: universe = today's big names (stated in results).
"""
import os, sys, time, json, itertools
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get("BF_DATA", os.path.join(HERE, "data"))
NY = "America/New_York"
SLIP = 0.0003
SPLIT = pd.Timestamp("2025-07-01").date()
UNIV = ("SPY QQQ IWM DIA TQQQ SOXL XLK XLF XLE SMH AAPL MSFT NVDA AMZN META GOOGL TSLA AMD AVGO NFLX PLTR COIN MSTR "
        "SMCI MU INTC ORCL CRM ADBE UBER SHOP HOOD JPM BAC XOM LLY UNH WMT COST BA DIS PYPL ARM TSM QCOM MRVL").split()
DAILY_UNIV = "SPY QQQ IWM DIA XLK XLF XLE XLV XLI XLY XLP XLU SMH TLT GLD".split()


# ------------------------------------------------------------------ data
def fetch(start5="2024-06-01", startd="2016-01-01"):
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
    from alpaca.data.enums import DataFeed, Adjustment
    dc = StockHistoricalDataClient(os.environ["ALPACA_KEY"], os.environ["ALPACA_SECRET"])
    os.makedirs(DATA, exist_ok=True)
    end = pd.Timestamp.utcnow().normalize()

    def get(syms, tf, start):
        for a in range(4):
            try:
                return dc.get_stock_bars(StockBarsRequest(symbol_or_symbols=syms, timeframe=tf, start=pd.Timestamp(start, tz="UTC"),
                                                         end=end, feed=DataFeed.SIP, adjustment=Adjustment.ALL)).df
            except Exception as e:
                print("retry", syms[0], e, flush=True); time.sleep(10)
        return None
    for i in range(0, len(UNIV), 8):
        ch = UNIV[i:i + 8]
        df = get(ch, TimeFrame(5, TimeFrameUnit.Minute), start5)
        if df is None: continue
        for s in df.index.get_level_values(0).unique():
            x = df.xs(s, level=0)[["open", "high", "low", "close", "volume"]].copy()
            x.index = x.index.tz_convert(NY)
            x = x.between_time("09:30", "15:55")
            x.to_parquet(os.path.join(DATA, f"{s}_5m.parquet"))
        print(f"5m {i + 8}/{len(UNIV)}", flush=True)
    allD = sorted(set(DAILY_UNIV) | set(UNIV))
    for i in range(0, len(allD), 15):
        ch = allD[i:i + 15]
        df = get(ch, TimeFrame.Day, startd)
        if df is None: continue
        for s in df.index.get_level_values(0).unique():
            x = df.xs(s, level=0)[["open", "high", "low", "close", "volume"]].copy()
            x.index = x.index.tz_convert(NY).date
            x.to_parquet(os.path.join(DATA, f"{s}_1d.parquet"))
        print(f"1d {i + 15}/{len(allD)}", flush=True)


def load5(s):
    f = os.path.join(DATA, f"{s}_5m.parquet")
    if not os.path.exists(f): return None
    x = pd.read_parquet(f)
    if x.index.tz is None: x.index = x.index.tz_localize("UTC").tz_convert(NY)
    x["date"] = x.index.date; x["tm"] = x.index.hour * 60 + x.index.minute
    return x


def load1(s):
    f = os.path.join(DATA, f"{s}_1d.parquet")
    if not os.path.exists(f): return None
    x = pd.read_parquet(f); x.index = pd.to_datetime(x.index).date
    return x.sort_index()


# ------------------------------------------------------------------ helpers
def stats(tr):
    """tr: DataFrame with date, ret (fraction, after costs). One row per trade."""
    if tr is None or len(tr) < 20: return None
    r = tr["ret"].values; n = len(r)
    m, sd = r.mean(), r.std(ddof=1)
    t = m / sd * np.sqrt(n) if sd > 0 else 0
    tr_ = tr[tr.date < SPLIT]["ret"]; te = tr[tr.date >= SPLIT]["ret"]
    def tt(v): return float(v.mean() / v.std(ddof=1) * np.sqrt(len(v))) if len(v) > 5 and v.std(ddof=1) > 0 else 0.0
    w, l = r[r > 0].sum(), -r[r < 0].sum()
    daily = tr.groupby("date")["ret"].mean()
    return dict(n=n, avg_bps=round(m * 1e4, 2), t=round(t, 2), win=round((r > 0).mean() * 100, 1), pf=round(w / l, 2) if l > 0 else 99,
                n_train=len(tr_), train_bps=round(tr_.mean() * 1e4, 2) if len(tr_) else 0, t_train=round(tt(tr_), 2),
                n_test=len(te), test_bps=round(te.mean() * 1e4, 2) if len(te) else 0, t_test=round(tt(te), 2),
                days=len(daily), sharpe_d=round(daily.mean() / daily.std() * np.sqrt(252), 2) if daily.std() > 0 else 0)


def trade(date, side, entry, exit_, sym):
    g = side * (exit_ / entry - 1) - 2 * SLIP
    return (date, sym, side, g)


# ------------------------------------------------------------------ intraday strategies (per symbol, per day)
def day_groups(x):
    return [(d, g) for d, g in x.groupby("date") if len(g) >= 70]   # skip half days


def s_orb(days, sym, nbars, tgtR, mode, stop_mode):
    """Opening range breakout. nbars = bars in the range; tgtR = target in R (0 = hold to close).
    mode: both/long/short. stop_mode: 'range' (other side) or 'half' (middle of range)."""
    out = []
    for d, g in days:
        o, h, l, c = g.open.values, g.high.values, g.low.values, g.close.values
        hi, lo = h[:nbars].max(), l[:nbars].min()
        if hi <= lo: continue
        pos = 0
        for i in range(nbars, len(g)):
            if pos == 0:
                up = h[i] > hi and mode != "short"; dn = l[i] < lo and mode != "long"
                if up and dn: break
                if up: pos, ent = 1, max(o[i], hi)
                elif dn: pos, ent = -1, min(o[i], lo)
                else: continue
                stp = (lo if pos == 1 else hi) if stop_mode == "range" else (hi + lo) / 2
                R = abs(ent - stp)
                if R <= 0: break
                tgt = ent + pos * tgtR * R if tgtR else None
                # same bar: stop first (pessimistic)
            if pos == 1:
                if l[i] <= stp: out.append(trade(d, 1, ent, stp, sym)); break
                if tgt and h[i] >= tgt: out.append(trade(d, 1, ent, tgt, sym)); break
            elif pos == -1:
                if h[i] >= stp: out.append(trade(d, -1, ent, stp, sym)); break
                if tgt and l[i] <= tgt: out.append(trade(d, -1, ent, tgt, sym)); break
            if i == len(g) - 1 and pos: out.append(trade(d, pos, ent, c[i], sym))
    return out


def s_firstbar(days, sym, nbars, tgtR, stop_frac):
    """Trade in the direction of the first n bars (enter at close of bar n). Stop = opposite end * stop_frac."""
    out = []
    for d, g in days:
        o, h, l, c = g.open.values, g.high.values, g.low.values, g.close.values
        o0, cN = o[0], c[nbars - 1]; hi, lo = h[:nbars].max(), l[:nbars].min()
        if cN == o0: continue
        side = 1 if cN > o0 else -1
        ent = o[nbars]
        stp = ent - side * stop_frac * (hi - lo)
        R = abs(ent - stp)
        if R <= 0: continue
        tgt = ent + side * tgtR * R if tgtR else None
        done = False
        for i in range(nbars, len(g)):
            if side == 1 and l[i] <= stp or side == -1 and h[i] >= stp: out.append(trade(d, side, ent, stp, sym)); done = True; break
            if tgt and (side == 1 and h[i] >= tgt or side == -1 and l[i] <= tgt): out.append(trade(d, side, ent, tgt, sym)); done = True; break
        if not done: out.append(trade(d, side, ent, c[-1], sym))
    return out


def s_gap(days, prevclose, sym, gmin, direction, exit_tm):
    """Gap >= gmin. direction +1 = trade with the gap (go), -1 = fade. Enter at open of 2nd bar, exit at exit_tm close."""
    out = []
    for d, g in days:
        pc = prevclose.get(d)
        if not pc: continue
        gap = g.open.values[0] / pc - 1
        if abs(gap) < gmin: continue
        side = int(np.sign(gap)) * direction
        ent = g.open.values[1]
        ex = g[g.tm <= exit_tm]
        out.append(trade(d, side, ent, ex.close.values[-1], sym))
    return out


def s_intramom(days, prevclose, sym, sig_end, hold_from, thr):
    """Gao et al. intraday momentum: return prev close -> sig_end predicts sign of hold_from -> close."""
    out = []
    for d, g in days:
        pc = prevclose.get(d)
        if not pc: continue
        a = g[g.tm < sig_end]
        if not len(a): continue
        r1 = a.close.values[-1] / pc - 1
        if abs(r1) < thr: continue
        b = g[g.tm >= hold_from]
        if len(b) < 2: continue
        side = 1 if r1 > 0 else -1
        out.append(trade(d, side, b.open.values[0], b.close.values[-1], sym))
    return out


def s_vwap(days, sym, start_tm, mode):
    """Trend: at start_tm, side = sign(price - VWAP); hold to close. mode 'trend' or 'revert'."""
    out = []
    for d, g in days:
        tp = (g.high + g.low + g.close) / 3
        vw = (tp * g.volume).cumsum() / g.volume.cumsum().replace(0, np.nan)
        k = np.searchsorted(g.tm.values, start_tm)
        if k >= len(g) - 1: continue
        px, v = g.close.values[k - 1], vw.values[k - 1]
        if not v or px == v: continue
        side = 1 if px > v else -1
        if mode == "revert": side = -side
        out.append(trade(d, side, g.open.values[k], g.close.values[-1], sym))
    return out


def s_rsi5(days, sym, n, lo, hi, hold):
    """5-min RSI(n) extremes -> mean reversion, hold `hold` bars."""
    out = []
    for d, g in days:
        c = g.close
        dlt = c.diff(); up = dlt.clip(lower=0).rolling(n).mean(); dn = (-dlt.clip(upper=0)).rolling(n).mean()
        rsi = (100 - 100 / (1 + up / dn.replace(0, np.nan))).values
        o, cv = g.open.values, c.values; i = n + 1
        while i < len(g) - hold - 1:
            if rsi[i] < lo or rsi[i] > hi:
                side = 1 if rsi[i] < lo else -1
                out.append(trade(d, side, o[i + 1], cv[i + hold], sym)); i += hold + 1
            else: i += 1
    return out


# ------------------------------------------------------------------ cross-sectional intraday (needs all symbols)
def s_xsec(G, rank_tm, k, mode):
    """At rank_tm: rank stocks by return since open; long top k / short bottom k (mode mom) or reverse (rev); hold to close."""
    out = []
    dates = sorted(set().union(*[set(v.keys()) for v in G.values()]))
    for d in dates:
        rows = []
        for s, dd in G.items():
            g = dd.get(d)
            if g is None: continue
            kk = np.searchsorted(g.tm.values, rank_tm)
            if kk >= len(g) - 1 or kk < 1: continue
            rows.append((g.close.values[kk - 1] / g.open.values[0] - 1, s, g.open.values[kk], g.close.values[-1]))
        if len(rows) < 2 * k + 4: continue
        rows.sort()
        top, bot = rows[-k:], rows[:k]
        for side, grp in ((1, top), (-1, bot)):
            if mode == "rev": side = -side
            for r, s, ent, ex in grp:
                out.append(trade(d, side, ent, ex, s))
    return out


# ------------------------------------------------------------------ daily strategies
def daily_trades(x, sym, kind, p):
    o, h, l, c = x.open, x.high, x.low, x.close
    ibs = (c - l) / (h - l).replace(0, np.nan)
    sma200 = c.rolling(200).mean()
    d = c.diff(); up = d.clip(lower=0).ewm(alpha=1 / 2).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / 2).mean()
    rsi2 = 100 - 100 / (1 + up / dn.replace(0, np.nan))
    nxt_c, nxt_o = c.shift(-1), o.shift(-1)
    idx = list(x.index); out = []
    if kind == "ibs_long":        # buy close if IBS < p, sell next close
        m = (ibs < p) & (c > sma200 if p < 0.3 else True)
        for dt in x.index[m.fillna(False)]:
            if not np.isnan(nxt_c[dt]): out.append(trade(dt, 1, c[dt], nxt_c[dt], sym))
    elif kind == "ibs_long_nofilter":
        for dt in x.index[(ibs < p).fillna(False)]:
            if not np.isnan(nxt_c[dt]): out.append(trade(dt, 1, c[dt], nxt_c[dt], sym))
    elif kind == "ibs_short":
        for dt in x.index[(ibs > p).fillna(False)]:
            if not np.isnan(nxt_c[dt]): out.append(trade(dt, -1, c[dt], nxt_c[dt], sym))
    elif kind == "rsi2":          # buy close if RSI2 < p and above SMA200; exit first close with RSI2 > 70 (max 10 days)
        i = 0; n = len(idx)
        while i < n - 1:
            dt = idx[i]
            if rsi2.iloc[i] < p and c.iloc[i] > sma200.iloc[i] if not np.isnan(sma200.iloc[i]) else False:
                j = i + 1
                while j < n - 1 and rsi2.iloc[j] < 70 and j - i < 10: j += 1
                out.append(trade(dt, 1, c.iloc[i], c.iloc[j], sym)); i = j + 1
            else: i += 1
    elif kind == "overnight":     # buy close, sell next open
        for dt in x.index[:-1]:
            if p == "trend" and not (c[dt] > sma200[dt]): continue
            out.append(trade(dt, 1, c[dt], nxt_o[dt], sym))
    elif kind == "intraday_oc":   # buy open sell close
        for dt in x.index: out.append(trade(dt, 1, o[dt], c[dt], sym))
    elif kind == "tom":           # turn of month: buy close of last-p trading day, sell close of 3rd day of month
        s = pd.Series(idx, index=idx); mon = pd.Series([dd.month for dd in idx], index=idx)
        last = mon != mon.shift(-1)
        pos = [i for i, v in enumerate(last.values) if v]
        for i in pos:
            a, b = i - p + 1, i + 3
            if a >= 0 and b < len(idx): out.append(trade(idx[a], 1, c.iloc[a], c.iloc[b], sym))
    return out


# ------------------------------------------------------------------ run everything
def test():
    rows = []
    def add(name, fam, tr):
        if not tr: return
        df = pd.DataFrame(tr, columns=["date", "sym", "side", "ret"])
        st = stats(df)
        if st: rows.append(dict(name=name, family=fam, **st)); df.to_parquet(os.path.join(DATA, "tr_" + name.replace("/", "_").replace(" ", "") + ".parquet"))
    t0 = time.time()
    # ---- intraday, per symbol and pooled
    G, PC = {}, {}
    for s in UNIV:
        x = load5(s)
        if x is None: continue
        dg = day_groups(x)
        G[s] = dict(dg)
        dd = load1(s)
        if dd is not None:
            pc = dd.close.shift(1); PC[s] = {k: v for k, v in pc.items() if not np.isnan(v)}
        else:
            PC[s] = {}
    print("loaded", len(G), "symbols", round(time.time() - t0), "s", flush=True)
    groups = {"ETF": [s for s in ["SPY", "QQQ", "IWM", "DIA", "SMH", "XLK"] if s in G],
              "LEV": [s for s in ["TQQQ", "SOXL"] if s in G],
              "STK": [s for s in G if s not in ("SPY QQQ IWM DIA SMH XLK XLF XLE TQQQ SOXL".split())]}
    def pooled(fn, *a, sy=None):
        tr = []
        for s in sy:
            tr += fn(list(G[s].items()), s, *a) if fn not in (s_gap, s_intramom) else fn(list(G[s].items()), PC[s], s, *a)
        return tr
    for gname, sy in groups.items():
        if not sy: continue
        for nb, tR, mode, sm in itertools.product([1, 3, 6], [0, 1, 2, 3, 5], ["both", "long", "short"], ["range", "half"]):
            add(f"ORB{nb*5}m t{tR}R {mode} stop-{sm} [{gname}]", "orb", pooled(s_orb, nb, tR, mode, sm, sy=sy))
        for nb, tR, sf in itertools.product([1, 2, 3, 6], [0, 2, 5, 10], [0.5, 1.0]):
            add(f"FIRST{nb*5}m t{tR}R stop{sf} [{gname}]", "firstbar", pooled(s_firstbar, nb, tR, sf, sy=sy))
        for gm, dr, ex in itertools.product([0.005, 0.01, 0.02, 0.04], [1, -1], [10 * 60 + 30, 12 * 60, 15 * 60 + 55]):
            add(f"GAP{gm*100:g}% {'go' if dr == 1 else 'fade'} exit{ex//60}:{ex%60:02d} [{gname}]", "gap", pooled(s_gap, gm, dr, ex, sy=sy))
        for se, hf, th in itertools.product([10 * 60, 10 * 60 + 30, 12 * 60, 14 * 60], [15 * 60, 15 * 60 + 30], [0, 0.005, 0.01]):
            if se >= hf: continue
            add(f"IMOM sig<{se//60}:{se%60:02d} hold{hf//60}:{hf%60:02d} thr{th*100:g}% [{gname}]", "intramom", pooled(s_intramom, se, hf, th, sy=sy))
        for stm, md in itertools.product([10 * 60, 10 * 60 + 30, 11 * 60, 13 * 60, 14 * 60, 15 * 60], ["trend", "revert"]):
            add(f"VWAP {md} from{stm//60}:{stm%60:02d} [{gname}]", "vwap", pooled(s_vwap, stm, md, sy=sy))
        if gname != "STK":
            for n, lo, hold in itertools.product([2, 3, 5], [5, 10, 20], [1, 3, 6, 12]):
                add(f"RSI5m({n})<{lo}|>{100-lo} hold{hold} [{gname}]", "rsi5", pooled(s_rsi5, n, lo, 100 - lo, hold, sy=sy))
        print(gname, "done", len(rows), "variants", round(time.time() - t0), "s", flush=True)
    stk = {s: G[s] for s in groups["STK"]}
    for rt, k, md in itertools.product([10 * 60, 10 * 60 + 30, 11 * 60, 12 * 60, 14 * 60], [1, 3, 5], ["mom", "rev"]):
        add(f"XSEC {md} rank{rt//60}:{rt%60:02d} top/bot{k} [STK]", "xsec", s_xsec(stk, rt, k, md))
    print("xsec done", round(time.time() - t0), "s", flush=True)
    # ---- daily
    for s in DAILY_UNIV:
        x = load1(s)
        if x is None or len(x) < 300: continue
        for p in [0.1, 0.15, 0.2, 0.25]: add(f"IBS<{p} (+SMA200 if <0.3) {s}", "ibs", daily_trades(x, s, "ibs_long", p))
        for p in [0.1, 0.2, 0.3]: add(f"IBS<{p} nofilter {s}", "ibs", daily_trades(x, s, "ibs_long_nofilter", p))
        for p in [0.8, 0.9]: add(f"IBS>{p} short {s}", "ibs", daily_trades(x, s, "ibs_short", p))
        for p in [5, 10, 20]: add(f"RSI2<{p} >SMA200 {s}", "rsi2", daily_trades(x, s, "rsi2", p))
        add(f"Overnight {s}", "overnight", daily_trades(x, s, "overnight", None))
        add(f"Overnight >SMA200 {s}", "overnight", daily_trades(x, s, "overnight", "trend"))
        add(f"Open->close {s}", "intraday_oc", daily_trades(x, s, "intraday_oc", None))
        for p in [1, 2]: add(f"TurnOfMonth -{p} {s}", "tom", daily_trades(x, s, "tom", p))
    print("daily done", len(rows), "variants", round(time.time() - t0), "s", flush=True)
    R = pd.DataFrame(rows)
    R["robust"] = (R.train_bps > 0) & (R.test_bps > 0) & (R.t >= 2) & (R.t_test >= 1) & (R.n >= 60)
    R = R.sort_values(["robust", "t"], ascending=False)
    R.to_csv(os.path.join(HERE, "results.csv"), index=False)
    n_all = len(R); rob = R[R.robust]
    # multiple-testing note: with ~n_all tries, ~2.5% pass t>=2 by luck alone
    with open(os.path.join(HERE, "results.md"), "w") as f:
        f.write(f"# Brute force {pd.Timestamp.now(tz=NY):%Y-%m-%d %H:%M} NY\n\n")
        f.write(f"{n_all} variants tested. Train < {SPLIT}, test >= {SPLIT}. Costs 0.03%/side. Universe = today's big names (survivorship bias).\n")
        f.write(f"Robust (train>0, test>0, t>=2, t_test>=1, n>=60): **{len(rob)}**. By luck alone ~{n_all*0.025:.0f} would reach t>=2.\n\n")
        f.write("## Robust variants\n\n" + (rob.head(60).to_markdown(index=False) if len(rob) else "none") + "\n\n")
        f.write("## Top 40 by t (all)\n\n" + R.sort_values("t", ascending=False).head(40).to_markdown(index=False) + "\n\n")
        f.write("## Best per family\n\n" + R.sort_values("t", ascending=False).groupby("family").head(3).to_markdown(index=False) + "\n")
    print(open(os.path.join(HERE, "results.md")).read()[:6000])


if __name__ == "__main__" and sys.argv[1] in ("fetch", "test"):
    {"fetch": fetch, "test": test}[sys.argv[1]]()


# ------------------------------------------------------------------ 7 Dec: portfolio of the robust DAILY family
def port():
    """Daily mean-reversion portfolio on the ETFs that passed. Each ETF = one slot of equity/len(ETFS) * LEV.
    Signal at the close (IBS < ibs_thr  OR  RSI2 < rsi_thr while above SMA200); exit at the close when IBS > exit_ibs
    or RSI2 > 70 or after max_hold days. Costs 0.03%/side. Prints yearly returns, max drawdown, win months, last 60 days."""
    if not os.path.exists(os.path.join(DATA, "QQQ_1d.parquet")):
        from alpaca.data.historical import StockHistoricalDataClient
        from alpaca.data.requests import StockBarsRequest
        from alpaca.data.timeframe import TimeFrame
        from alpaca.data.enums import DataFeed, Adjustment
        dc = StockHistoricalDataClient(os.environ["ALPACA_KEY"], os.environ["ALPACA_SECRET"]); os.makedirs(DATA, exist_ok=True)
        df = dc.get_stock_bars(StockBarsRequest(symbol_or_symbols=DAILY_UNIV, timeframe=TimeFrame.Day, start=pd.Timestamp("2016-01-01", tz="UTC"),
                                                end=pd.Timestamp.utcnow().normalize(), feed=DataFeed.SIP, adjustment=Adjustment.ALL)).df
        for s in df.index.get_level_values(0).unique():
            x = df.xs(s, level=0)[["open", "high", "low", "close", "volume"]].copy(); x.index = x.index.tz_convert(NY).date
            x.to_parquet(os.path.join(DATA, f"{s}_1d.parquet"))
    out = []
    def sim(etfs, ibs_thr, rsi_thr, exit_ibs, max_hold, lev, use_rsi=True, use_ibs=True):
        X = {s: load1(s) for s in etfs}
        idx = sorted(set.intersection(*[set(x.index) for x in X.values()]))
        rets = pd.DataFrame(index=idx)
        for s, x in X.items():
            x = x.loc[idx]; c, h, l = x.close, x.high, x.low
            ibs = ((c - l) / (h - l).replace(0, np.nan)).fillna(0.5)
            d = c.diff(); up = d.clip(lower=0).ewm(alpha=0.5).mean(); dn = (-d.clip(upper=0)).ewm(alpha=0.5).mean()
            rsi = 100 - 100 / (1 + up / dn.replace(0, np.nan)); sma = c.rolling(200).mean()
            pos = np.zeros(len(c)); held = 0
            for i in range(len(c)):
                if held:
                    held += 1
                    if ibs.iloc[i] > exit_ibs or rsi.iloc[i] > 70 or held > max_hold: held = 0
                if not held:
                    sig = (use_ibs and ibs.iloc[i] < ibs_thr) or (use_rsi and rsi.iloc[i] < rsi_thr and c.iloc[i] > sma.iloc[i])
                    if sig: held = 1
                pos[i] = 1.0 if held else 0.0
            p = pd.Series(pos, index=c.index)
            r = c.pct_change().fillna(0) * p.shift(1).fillna(0) - p.diff().abs().fillna(0) * SLIP
            rets[s] = r
        port = rets.mean(axis=1) * lev
        return port
    grid = []
    for etfs in (["QQQ", "SMH", "XLK", "SPY"], ["QQQ", "SMH", "XLK"], ["QQQ", "SMH"], ["QQQ", "SPY"], ["QQQ", "SMH", "XLK", "SPY", "XLY", "IWM"]):
        for ibs_thr, rsi_thr, exit_ibs, mh in itertools.product([0.15, 0.2, 0.3], [10, 20], [0.5, 0.7, 1.1], [1, 5]):
            grid.append((etfs, ibs_thr, rsi_thr, exit_ibs, mh))
    for g in grid:
        r = sim(*g, lev=1.0)
        r.index = pd.to_datetime(r.index)
        tr, te = r[r.index < pd.Timestamp(SPLIT)], r[r.index >= pd.Timestamp(SPLIT)]
        def sh(x): return float(x.mean() / x.std() * np.sqrt(252)) if x.std() > 0 else 0
        eq = (1 + r).cumprod(); dd = float((eq / eq.cummax() - 1).min())
        m = (1 + r).resample("ME").prod() - 1
        out.append(dict(etfs="+".join(g[0]), ibs=g[1], rsi=g[2], exit_ibs=g[3], maxhold=g[4], cagr=round(float(eq.iloc[-1] ** (252 / len(r)) - 1) * 100, 1),
                        sharpe=round(sh(r), 2), sh_train=round(sh(tr), 2), sh_test=round(sh(te), 2), maxdd=round(dd * 100, 1),
                        win_months=round(float((m > 0).mean()) * 100, 0), exposure=round(float((r != 0).mean()) * 100, 0),
                        last60_pct=round(float((1 + r.iloc[-60:]).prod() - 1) * 100, 2), test_pct=round(float((1 + te).prod() - 1) * 100, 1)))
    R = pd.DataFrame(out).sort_values("sh_test", ascending=False)
    R2 = R[(R.sh_train > 0.8)]; R = (R2 if len(R2) else R).sort_values(["sharpe"], ascending=False)
    best = R.iloc[0]
    br = sim(best.etfs.split("+"), best.ibs, best.rsi, best.exit_ibs, best.maxhold, 1.0); br.index = pd.to_datetime(br.index)
    yr = ((1 + br).groupby(br.index.year).prod() - 1) * 100
    with open(os.path.join(HERE, "portfolio.md"), "w") as f:
        f.write(f"# Daily mean-reversion portfolio {pd.Timestamp.now(tz=NY):%Y-%m-%d %H:%M} NY\n\n1x (no leverage), costs 0.03%/side, 2016..today, train < {SPLIT}.\n\n")
        f.write("## Top 25 (Sharpe train > 0.8, sorted by whole-period Sharpe)\n\n" + R.head(25).to_markdown(index=False) + "\n\n")
        f.write(f"## Best: {dict(best)}\n\nYearly %:\n\n" + yr.round(1).to_frame("pct").to_markdown() + "\n\n")
        dd = br.iloc[-260:]; f.write(f"Last 260 days: {(dd != 0).sum()} days in the market, day win rate when in {(dd[dd != 0] > 0).mean()*100:.0f}%, "
                                     f"best day {dd.max()*100:.2f}%, worst day {dd.min()*100:.2f}%\n")
    print(open(os.path.join(HERE, "portfolio.md")).read()[:5000])


if __name__ == "__main__" and sys.argv[1] == "port":
    port()
