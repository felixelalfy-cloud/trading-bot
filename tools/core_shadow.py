"""12 Dec 2026 (mission M4): SHADOW of the paper core from end-of-day data, so the forward test keeps a record even on days
the engine does not run (workflows off, late crons). No orders, no keys. Rules frozen 12 Dec 2026 = live config:
  MRD: QQQ/SMH/XLK, 1/3 each, on when IBS < 0.3 or (RSI2 < 20 and close > SMA200), bought at the close, held while on.
  ROT: 0.5 x the better of TLT/IAU by 126-day return if > 0, else cash; decided on the first day and at each month-end close.
  PEAD is NOT included (needs earnings data; tracked by the engine itself). Cost 0.03%/side.
Compare with the real paper equity in the scorecard: a gap = missed runs or execution (15:50 vs close)."""
import sys, numpy as np, pandas as pd
START = "2026-12-14"
MRD = ["QQQ", "SMH", "XLK"]; ROT = ["TLT", "IAU"]; COST = 0.0003
AUCT = "SPTL"  # 12 Dec 2026: pre-auction short sleeve (0.5 short, days -4..0 of each 30y auction), own line, NOT in the band
TME = "VGLT"   # 13 Dec 2026: month-end Treasury sleeve (0.5, last 3 trading days), shown as its own line; NOT in the frozen M4 band


def rsi2(c):
    d = c.diff(); up = d.clip(lower=0).ewm(alpha=0.5).mean(); dn = (-d.clip(upper=0)).ewm(alpha=0.5).mean()
    return 100 - 100 / (1 + up / dn)


def weights(C, H, L, start=START):
    """target weights decided at each close (applied to the next day's return)."""
    idx = C.index; w = pd.DataFrame(0.0, index=idx, columns=MRD + ROT)
    for s in MRD:
        c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]).replace(0, np.nan)
        w[s] = ((ibs < 0.3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float) / len(MRD)
    mom = C[ROT] / C[ROT].shift(126) - 1
    me = pd.Series(idx, index=idx).groupby(idx.to_period("M")).transform("max") == idx
    first = idx[idx >= pd.Timestamp(start)]
    dec = me.copy()
    if len(first): dec[first[0]] = True          # first decision on the first shadow day
    cur = {a: 0.0 for a in ROT}; rows = []
    for d in idx:
        if dec[d] and d >= pd.Timestamp(start):
            m = mom.loc[d].dropna(); m = m[m > 0]; cur = {a: 0.0 for a in ROT}
            if len(m): cur[m.idxmax()] = 0.5
        rows.append(cur.copy())
    w[ROT] = pd.DataFrame(rows, index=idx)
    w.loc[w.index < pd.Timestamp(start)] = 0.0
    return w


def run(C, H, L, start=START):
    w = weights(C, H, L, start); R = C[w.columns].pct_change().fillna(0)
    r = (w.shift(1).fillna(0) * R).sum(axis=1) - w.diff().abs().sum(axis=1).fillna(0) * COST
    r = r[r.index > pd.Timestamp(start)] if (r.index > pd.Timestamp(start)).any() else r.iloc[0:0]
    return r, w


# 12 Dec 2026 (research/mission/m4_decision_rule.md): 5% drawdown band from the unseen-period bootstrap, by months elapsed
BAND = [(3, -0.125), (6, -0.157), (12, -0.197), (24, -0.238)]


def band_status(r):
    """r: daily returns since start. Returns 'OK ...' or 'STOP ...' text (fixed rule, set before any forward data)."""
    if len(r) == 0: return "M4 band: no data yet."
    eq = (1 + r).cumprod(); dd = ((eq / eq.cummax()) - 1).min(); months = len(r) / 21
    lim = next((b for m, b in BAND if months <= m), BAND[-1][1])
    tag = "STOP & review (drawdown outside the 5% bootstrap band)" if dd < lim else "OK (inside the band)"
    return f"M4 band: {months:.1f} months, max DD {dd*100:.1f}% vs limit {lim*100:.1f}% -> {tag}. Pass check mid-March 2027."


def tme_run(C, start=START, w=0.5, n=3):
    """13 Dec 2026: 'tme' sleeve from EOD data: hold VGLT (weight w) for the return of the last n trading days of each month.
    Month length from the index (a month still running counts only the days so far, so the shadow may enter late in a
    live month; fine for a record that is read after month end)."""
    if TME not in C.columns: return pd.Series(dtype=float)
    c = C[TME].dropna(); idx = c.index; ym = idx.to_period("M")
    rank = pd.Series(1, index=idx).groupby(ym).cumsum(); cnt = pd.Series(1, index=idx).groupby(ym).transform("sum")
    try:     # 13 Dec 2026: running month -> add the trading days still to come (same fix as cfd_shadow)
        from cfd_shadow import NYSE_HOL
        last = idx[-1]; left = [d for d in pd.bdate_range(last + pd.Timedelta(days=1), last + pd.offsets.MonthEnd(0)) if d.strftime("%Y-%m-%d") not in NYSE_HOL]
        cnt[ym == last.to_period("M")] += len(left)
    except Exception:
        pass
    win = ((cnt - rank) < n).astype(float)
    r = w * win * c.pct_change().fillna(0) - w * win.diff().abs().fillna(0) * COST
    return r[r.index > pd.Timestamp(start)]


def auct_run(C, start=START, w=0.5, dates=None, pre=5):
    """12 Dec 2026: 'auct' sleeve from EOD data: SHORT SPTL (weight w) over return days -(pre-1)..0 of each auction date
    (= short at the close of day -pre, cover at the auction-day close). dates: list of dates (default research/brute/auctions_30y.json)."""
    if AUCT not in C.columns: return pd.Series(dtype=float)
    if dates is None:
        import json, os
        dates = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "research/brute/auctions_30y.json")))["dates"]
    c = C[AUCT].dropna(); idx = c.index; win = pd.Series(0.0, index=idx)
    for a in pd.to_datetime(list(dates)):
        i = idx.searchsorted(a)
        if i < len(idx) and idx[i] == a: win.iloc[max(0, i - pre + 1):i + 1] = 1.0
    r = -w * win * c.pct_change().fillna(0) - w * win.diff().abs().fillna(0) * COST
    return r[r.index > pd.Timestamp(start)]


def auct_line(C, start=START):
    a = auct_run(C, start)
    if len(a) == 0: return ""
    return (f"\n\nAUCT shadow (SPTL 0.5 short, days -4..0 of each 30y auction, separate from the band): "
            f"{((1 + a).prod() - 1) * 100:+.2f}% = {50000 * ((1 + a).prod() - 1):+,.0f} USD on 50k ({int((a != 0).sum())} active days).")


LAST_R = None   # daily core returns of the last report() (for the combined engine shadow)


def report(px=None, start=START):
    if px is None:
        import yfdl   # 17 Dec 2026: retries if yfinance drops a symbol
        px = yfdl.full(MRD + ROT + [TME, AUCT], start="2025-06-01")
    C, H, L = px["Close"], px["High"], px["Low"]
    r, w = run(C, H, L, start)
    global LAST_R
    LAST_R = r
    if len(r) == 0: return f"Core shadow (MRD + 0.5 ROT, EOD): starts {start} (no data yet)."
    eq = (1 + r).cumprod(); q = C["QQQ"].pct_change().loc[r.index]; qe = (1 + q).cumprod()
    now = {k: round(v, 2) for k, v in w.iloc[-1].items() if v}
    return (f"Core shadow (MRD + 0.5 ROT, EOD, no PEAD) since {start} ({len(r)} days): {(eq.iloc[-1]-1)*100:+.2f}% "
            f"= {50000*(eq.iloc[-1]-1):+,.0f} USD on 50k (QQQ {(qe.iloc[-1]-1)*100:+.2f}%), max DD {((eq/eq.cummax())-1).min()*100:.1f}%. "
            f"Holding after last close: {now or 'cash'}\n\n" + band_status(r) + tme_line(C, start) + auct_line(C, start))


def tme_line(C, start=START):
    t = tme_run(C, start)
    if len(t) == 0: return ""
    done = t[t.index.to_period("M") < t.index[-1].to_period("M")]   # only finished months are exact
    return (f"\n\nTME shadow (VGLT 0.5, last 3 trading days of each finished month, separate from the band): "
            f"{((1 + done).prod() - 1) * 100:+.2f}% = {50000 * ((1 + done).prod() - 1):+,.0f} USD on 50k over {done.index.to_period('M').nunique()} month(s).")


if __name__ == "__main__":
    print(report(start=sys.argv[1] if len(sys.argv) > 1 else START))
