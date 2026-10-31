# Honest earnings-drift backtest (fixes survivorship bias + adds costs + position cap).
# Universe = ~100 largest US stocks as of Jan 2020 (NOT today's winners), incl. ones that
# later fell or were acquired. Delisted names are kept in the list; if Yahoo has no data
# for them anymore they are reported as missing (remaining survivorship bias, stated).
# Rule: reaction-day gap > G% and close > open -> buy at that close, hold H trading days.
# Cost 0.10% per round trip. Max 10 open positions, equal size (10% of equity each).
import time, sys, yfinance as yf, pandas as pd, numpy as np

UNIVERSE_JAN2020 = """AAPL MSFT GOOGL AMZN META BRK-B JPM JNJ V PG XOM T BAC MA UNH INTC HD VZ DIS
WFC KO CVX MRK PFE CMCSA PEP CSCO BA WMT ORCL C ADBE NFLX ABT MCD NVDA CRM PYPL MDT ABBV
AMGN TMO LLY COST NKE ACN HON IBM PM UNP TXN NEE BMY AVGO LMT LIN SBUX AMT QCOM UPS DHR
MMM GILD LOW AXP CHTR MO GE CVS BKNG MDLZ USB CAT GS MS BLK ELV CI FIS ISRG SYK TJX DUK SO
RTX TMUS SPGI ADP PNC CB BDX CSX INTU ZTS CME CL MU WBA KHC TGT
ATVI TWTR XLNX RTN AGN CELG""".split()   # last row: acquired/merged - usually gone from Yahoo
START, COST, MAX_POS, SPLIT = "2020-06-01", 0.10, 10, "2023-07-01"
OUT = "research/earnings_honest_results.txt"

px = yf.download(UNIVERSE_JAN2020 + ["SPY"], start="2020-01-01", auto_adjust=True,
                 progress=False, group_by="ticker", threads=True)
spy = px["SPY"].Close.dropna()
dates = spy.index

events, missing = [], []
for t in UNIVERSE_JAN2020:
    p = px[t].dropna() if t in px.columns.get_level_values(0) else pd.DataFrame()
    ed = None
    for _ in range(3):
        try: ed = yf.Ticker(t).get_earnings_dates(limit=40); break
        except Exception: time.sleep(3)
    if p.empty or ed is None or ed.empty: missing.append(t); continue
    idx = p.index
    for dt, r in ed.iterrows():
        if pd.isna(r.get("Reported EPS")): continue
        d = dt.tz_localize(None) if dt.tzinfo else dt
        if d < pd.Timestamp(START): continue
        day = pd.Timestamp(d.date())   # after ~noon -> reaction next day, else same day
        pos = idx.searchsorted(day + pd.Timedelta(days=1) if d.hour >= 12 else day)
        if pos < 1 or pos >= len(idx): continue
        prev_c, o, c = p.Close.iloc[pos-1], p.Open.iloc[pos], p.Close.iloc[pos]
        events.append(dict(ticker=t, day=idx[pos], pos=pos, gap=(o/prev_c-1)*100, held=c > o,
                           eps=r.get("Reported EPS"), est=r.get("EPS Estimate")))
    time.sleep(0.3)
ev = pd.DataFrame(events).drop_duplicates(["ticker", "day"]).sort_values("day")

def signals(gap_min, hold, exclude=()):
    """All qualifying trades with enough future data; returns net of costs, excess vs SPY."""
    rows = []
    for e in ev[(ev.gap > gap_min) & ev.held & ~ev.ticker.isin(exclude)].itertuples():
        c = px[e.ticker].Close.dropna()
        if e.pos + hold >= len(c): continue
        d0, d1 = c.index[e.pos], c.index[e.pos + hold]
        ret = (c.iloc[e.pos + hold] / c.iloc[e.pos] - 1) * 100 - COST
        sp = (spy.loc[d1] / spy.loc[d0] - 1) * 100
        rows.append(dict(ticker=e.ticker, entry=d0, exit=d1, gap=e.gap, ret=ret, ex=ret - sp))
    return pd.DataFrame(rows)

def portfolio(sig):
    """Max MAX_POS open, each entered with equity/MAX_POS at the entry close. Cash earns 0.
    Same-day signals ranked by biggest gap. Returns taken trades + equity curve."""
    if sig.empty: return sig, pd.Series(dtype=float)
    sig = sig.sort_values(["entry", "gap"], ascending=[True, False])
    cash, open_, taken, curve = 1.0, [], [], {}
    by_day = {d: g for d, g in sig.groupby("entry")}
    for d in dates[dates >= sig.entry.min()]:
        for pos_ in [x for x in open_ if x["exit"] == d]:      # exits first (at close)
            cash += pos_["size"] * (1 + (pos_["ret"]) / 100); open_.remove(pos_)
        mtm = lambda x: x["size"] * px[x["ticker"]].Close.loc[d] / x["p0"] if d in px[x["ticker"]].Close.index else x["size"]
        eq = cash + sum(mtm(x) for x in open_)
        for s in (by_day[d].itertuples() if d in by_day else []):
            if len(open_) >= MAX_POS: break
            size = eq / MAX_POS
            cash -= size
            open_.append(dict(ticker=s.ticker, exit=s.exit, ret=s.ret, size=size,
                              p0=px[s.ticker].Close.loc[d]))
            taken.append(s._asdict())
        curve[d] = cash + sum(mtm(x) for x in open_)
        if not open_ and d > sig.exit.max(): break
    return pd.DataFrame(taken), pd.Series(curve)

def stats(x):
    if len(x) < 2: return f"n={len(x):3d}  -"
    t = x.ex.mean() / (x.ex.std(ddof=1) / np.sqrt(len(x)))
    return (f"n={len(x):3d}  avg {x.ret.mean():+.2f}%  vs SPY {x.ex.mean():+.2f}%  "
            f"win(vs SPY) {np.mean(x.ex > 0)*100:.0f}%  t={t:+.2f}")

lines = [f"Universe: {len(UNIVERSE_JAN2020)} largest US stocks of Jan 2020; "
         f"{len(UNIVERSE_JAN2020)-len(missing)} with data. Missing (no Yahoo data): {' '.join(missing) or '-'}",
         f"Earnings events since {START}: {len(ev)}. Cost {COST}%/round trip, max {MAX_POS} positions, equal size.",
         f"Returns per trade are net of cost; 'vs SPY' = minus SPY over the same days. Split at {SPLIT}.", ""]
verdict = []
for gap_min in (3, 5):
    for hold in (5, 10, 20):
        sig = signals(gap_min, hold)
        tk, curve = portfolio(sig)
        if tk.empty: lines.append(f"gap>{gap_min}% hold {hold}d: no trades"); continue
        a, b = tk[tk.entry < SPLIT], tk[tk.entry >= SPLIT]
        dd = (curve / curve.cummax() - 1).min() * 100
        spy_c = spy.loc[curve.index]; spy_dd = (spy_c / spy_c.cummax() - 1).min() * 100
        cagr = (curve.iloc[-1] ** (252 / len(curve)) - 1) * 100
        top5 = tk.groupby("ticker").ex.sum().nlargest(5).index.tolist()
        tk_x, _ = portfolio(signals(gap_min, hold, exclude=top5))
        ok = a.ex.mean() > 1 and b.ex.mean() > 1
        verdict.append((gap_min, hold, ok))
        lines += [f"## gap > +{gap_min}% & close > open, hold {hold}d   (signals {len(sig)}, taken {len(tk)} under cap)",
                  f"  ALL     {stats(tk)}", f"  2020-23 {stats(a)}", f"  2023-26 {stats(b)}",
                  f"  Portfolio: total {(curve.iloc[-1]-1)*100:+.1f}%, CAGR {cagr:+.1f}%, max DD {dd:.1f}% (SPY max DD same span {spy_dd:.1f}%)",
                  f"  Without 5 best stocks ({' '.join(top5)}): {stats(tk_x)}",
                  f"  >+1%/trade vs SPY in BOTH periods: {'YES' if ok else 'NO'}", ""]
main = [v for v in verdict if v[:2] == (3, 20)]
lines.append("VERDICT (main rule gap>3%, hold 20d): " + ("YES" if main and main[0][2] else "NO") +
             " | configs passing: " + (", ".join(f"gap>{g}/{h}d" for g, h, ok in verdict if ok) or "none"))
txt = "\n".join(lines)
print(txt)
open(OUT, "w").write(txt + "\n")
