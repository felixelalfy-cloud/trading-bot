"""18 Nov 2026 night run: EXITS + relative-strength setups on RECENT data (last ~60 trading days, yfinance 5-min).
Replica of the Claude bot's weak_S (and mirror strong_L) at its check times, then 6 exit rules.
Signal at T (09:55 / 11:55 NY) uses bars up to T-15 min (bot data is ~15 min delayed); entry = open of the bar at T.
weak_S: day % vs prev close <= -3, RS (stock% - QQQ%) <= -3, price < VWAP, price <= prior 20-day low close... (loose: below prior 10d low)
stop = VWAP + 0.25 x ATR14(daily) (short), risk >= 0.4% of price; max 3 per check (most negative RS). Mirror for strong_L.
Costs: 3 bp per side of price, converted to R. Management only at check times every 30 min (bot runs are sparse), peak = close at checks.
"""
import sys, numpy as np, pandas as pd, yfinance as yf

U = ("AAPL MSFT NVDA AMZN META GOOGL TSLA AVGO AMD NFLX CRM ORCL ADBE NOW INTU PLTR SNOW CRWD PANW ZS NET DDOG MDB SHOP UBER ABNB "
     "COIN HOOD MSTR RBLX ARM MU INTC QCOM TXN AMAT LRCX KLAC MRVL SMCI DELL HPE ANET CSCO IBM ACN PYPL SQ AFRM SOFI DKNG "
     "LULU NKE TGT WMT COST HD LOW SBUX MCD CMG DIS ROKU SPOT TTD APP RDDT CVNA ENPH FSLR TSM BABA PDD JD BIDU "
     "BA LMT RTX CAT DE GE UNH LLY ABBV PFE MRNA JNJ XOM CVX OXY SLB JPM GS MS BAC C WFC SCHW V MA AXP F GM RIVN LCID "
     "NIO TEAM WDAY HUBS DOCU ZM OKTA TWLO U PATH AI IONQ RGTI SNAP PINS ETSY EBAY BKNG MAR DAL UAL AAL CCL").split()

def load():
    d5 = yf.download(U + ["QQQ"], period="60d", interval="5m", progress=False, auto_adjust=False, group_by="ticker", threads=True)
    dd = yf.download(U + ["QQQ"], period="9mo", interval="1d", progress=False, auto_adjust=False, group_by="ticker", threads=True)
    return d5, dd

def prep(d5, dd, s):
    try:
        b = d5[s].dropna(); d = dd[s].dropna()
    except KeyError:
        return None, None
    if not len(b): return None, None
    b = b.copy(); b.index = b.index.tz_convert("America/New_York")
    b["day"] = b.index.date
    tp = (b.High + b.Low + b.Close) / 3
    b["pv"] = (tp * b.Volume).groupby(b.day).cumsum(); b["vv"] = b.Volume.groupby(b.day).cumsum()
    b["vwap"] = b.pv / b.vv.replace(0, np.nan)
    d = d.copy(); d.index = pd.to_datetime(d.index).date
    tr = pd.concat([d.High - d.Low, (d.High - d.Close.shift()).abs(), (d.Low - d.Close.shift()).abs()], axis=1).max(axis=1)
    d["atr"] = tr.rolling(14).mean().shift(1); d["pc"] = d.Close.shift(1)
    d["lo10"] = d.Low.rolling(10).min().shift(1); d["hi10"] = d.High.rolling(10).max().shift(1)
    return b, d

EXITS = {
  "fixed2R": dict(be=None, trail=None, tgt=2.0),
  "new_BE1_trail1.5_4R": dict(be=1.0, trail=(1.5, 1.0), tgt=4.0),
  "BE1_2R": dict(be=1.0, trail=None, tgt=2.0),
  "noTarget_close": dict(be=None, trail=None, tgt=None),
  "trail1.5_noTgt": dict(be=None, trail=(1.5, 1.0), tgt=None),
  "BE1_noTgt": dict(be=1.0, trail=None, tgt=None),
  "fixed3R": dict(be=None, trail=None, tgt=3.0),
}

def run_exit(bars, long, entry, stop0, rule, cost_r):
    r = abs(entry - stop0); stop = stop0; peak = entry
    tgt = None if rule["tgt"] is None else (entry + rule["tgt"] * r if long else entry - rule["tgt"] * r)
    for ts, b in bars.iterrows():
        if ts.time() >= pd.Timestamp("15:35").time():
            break
        hi, lo = b.High, b.Low
        if long:
            if lo <= stop: return (stop - entry) / r - cost_r
            if tgt and hi >= tgt: return (tgt - entry) / r - cost_r
        else:
            if hi >= stop: return (entry - stop) / r - cost_r
            if tgt and lo <= tgt: return (entry - tgt) / r - cost_r
        last = b.Close
        # management at check times only (bar closing on :25/:55 -> run at :00/:30)
        if ts.minute in (25, 55):
            peak = max(peak, b.Close) if long else min(peak, b.Close)
            best = ((peak - entry) if long else (entry - peak)) / r
            want = None
            if rule["trail"] and best >= rule["trail"][0]:
                want = peak - rule["trail"][1] * r if long else peak + rule["trail"][1] * r
            elif rule["be"] and best >= rule["be"]:
                want = entry
            if want is not None:
                stop = max(stop, want) if long else min(stop, want)
    return ((last - entry) if long else (entry - last)) / r - cost_r

def main():
    d5, dd = load()
    qb, qd = prep(d5, dd, "QQQ")
    days = sorted(set(qb.day))
    trades = []
    for s in U:
        b, d = prep(d5, dd, s)
        if b is None: continue
        for day in days:
            bd = b[b.day == day]
            qbd = qb[qb.day == day]
            if len(bd) < 60 or day not in d.index or day not in qd.index: continue
            row = d.loc[day]; qpc = qd.loc[day, "pc"]
            if not np.isfinite(row.atr) or not np.isfinite(row.lo10): continue
            for T in ("09:55", "11:55"):
                t = pd.Timestamp(f"{day} {T}").tz_localize("America/New_York")
                seen = bd[bd.index <= t - pd.Timedelta(minutes=20)]  # last closed bar ~15 min old
                qseen = qbd[qbd.index <= t - pd.Timedelta(minutes=20)]
                after = bd[bd.index >= t]
                if not len(seen) or not len(qseen) or not len(after): continue
                px = seen.Close.iloc[-1]; vw = seen.vwap.iloc[-1]
                chg = 100 * (px / row.pc - 1); rs = chg - 100 * (qseen.Close.iloc[-1] / qpc - 1)
                entry = after.Open.iloc[0]
                for side in ("S", "L"):
                    if side == "S" and chg <= -3 and rs <= -3 and px < vw and seen.Low.min() < row.lo10:
                        stop = vw + 0.25 * row.atr; long = False
                    elif side == "L" and chg >= 3 and rs >= 3 and px > vw and seen.High.max() > row.hi10:
                        stop = vw - 0.25 * row.atr; long = True
                    else:
                        continue
                    r = abs(entry - stop)
                    if r < 0.004 * entry or (long and stop >= entry) or ((not long) and stop <= entry): continue
                    cost_r = 0.0006 * entry / r
                    res = {k: run_exit(after, long, entry, stop, v, cost_r) for k, v in EXITS.items()}
                    trades.append(dict(day=day, T=T, sym=s, side=side, rs=rs, **res))
    df = pd.DataFrame(trades)
    # max 3 per (day, T, side), strongest |RS|
    df["ars"] = df.rs.abs()
    df = df.sort_values("ars", ascending=False).groupby(["day", "T", "side"]).head(3)
    cut = days[-20]
    df["win"] = np.where(df.day >= cut, "last20", "prev40")
    df.to_csv("/tmp/claude-0/-home-claude-trading-bot/3aa5ffea-1b0d-5277-933e-c91785891151/scratchpad/exits_trades.csv", index=False)
    pd.set_option("display.width", 220)
    for side in ("S", "L"):
        x = df[df.side == side]
        print(f"\n=== {side}  n={len(x)}  (last20 n={sum(x.win=='last20')})  days {days[0]}..{days[-1]}")
        rows = []
        for k in EXITS:
            rows.append(dict(exit=k, avgR=x[k].mean(), totR=x[k].sum(), last20=x[x.win == "last20"][k].mean(), prev40=x[x.win == "prev40"][k].mean(),
                             T0955=x[x["T"] == "09:55"][k].mean(), T1155=x[x["T"] == "11:55"][k].mean(),
                             worst=x[k].min(), best=x[k].max(), p90=x[k].quantile(.9), se=x[k].std() / np.sqrt(len(x))))
        print(pd.DataFrame(rows).round(3).to_string(index=False))
        # big-day test: per-day sum, top 5 days
        g = x.groupby("day")[list(EXITS)].sum()
        print("top-5 days sum R:", g.apply(lambda c: c.nlargest(5).sum()).round(2).to_dict())
        print("worst-5 days sum R:", g.apply(lambda c: c.nsmallest(5).sum()).round(2).to_dict())

if __name__ == "__main__":
    main()
