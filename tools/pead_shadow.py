"""12 Dec 2026 (mission M4): PEAD SHADOW from end-of-day data, so the PEAD forward test keeps a record even on days the
paper engine does not run (workflows off, late crons). No orders, no keys. Rules frozen = live config (tools/pead.py):
  reaction day = first session after the earnings release (same day if released before 12:00 NY)
  enter at the reaction-day CLOSE if gap (open / prev close - 1) >= 5%, close > open (gap held), EPS surprise > 0
  10% per trade (5% if gap < 10% and surprise < 10%, since 12 Dec pm), max 5 open, hold 40 trading days, exit at the close. Cost 0.05%/side. Excess vs SPY over the same days.
The engine buys at 15:50 (price > open); the shadow uses close > open -> small timing differences are expected."""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pead

START = "2026-12-14"
COST = 0.0005
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = os.path.join(ROOT, "research/brute/live_tomorrow.json")


def live_params():
    """all PEAD sleeves (pead, peadw): symbols in config order, base params of the first sleeve, per-symbol params."""
    cfg = json.load(open(CFG))
    sts = [s for s in cfg["strategies"] if s["kind"] == "pead" and not s.get("off")]   # 13 Dec 2026: 'off' sleeves make no entries
    pmap, rank = {}, {}
    for k, st in enumerate(sts):
        for x in st["symbols"]:
            pmap.setdefault(x, st.get("p", {})); rank.setdefault(x, k)
    return list(pmap), sts[0].get("p", {}), pmap, rank


def trades(O, C, releases, start=START, gap=0.05, w=0.10, max_open=5, hold=40, bench="SPY", p=None, pmap=None, rank=None):
    """O, C: DataFrames (dates x symbols, incl. bench). releases: {sym: [(ts, surprise%), ...]}.
    Returns a DataFrame of trades (open ones have exit=None and are marked to the last close)."""
    days = list(C.index.date)
    cands = []
    for sym, rels in releases.items():
        if sym not in C.columns: continue
        for ts, sp in rels:
            rd = pead.reaction_day(pd.Timestamp(ts).to_pydatetime(), days)
            if rd is None or rd < pd.Timestamp(start).date(): continue
            i = days.index(rd)
            if i == 0: continue
            o, c, pc = O[sym].iloc[i], C[sym].iloc[i], C[sym].iloc[i - 1]
            if not (o == o and c == c and pc == pc): continue
            ok, why = pead.signal(rd, ts, days, o, pc, c, sp, gap)
            ps = (pmap or {}).get(sym, p)
            cw = pead.weight(o, pc, sp, ps) if ps else w
            cands.append(dict(sym=sym, day=rd, i=i, ok=ok and cw > 0, why=why if cw > 0 else "weak event (strong-only sleeve)", w=cw,
                              rank=(rank or {}).get(sym, 0), gap=o / pc - 1 if pc else np.nan))
    out = []
    for cd in sorted(cands, key=lambda x: (x["day"], x["rank"], x["sym"])):
        if not cd["ok"]: continue
        n_open = sum(1 for t in out if t["i_in"] <= cd["i"] < t["i_out"])
        if n_open >= max_open: continue
        if any(t["sym"] == cd["sym"] and t["i_in"] <= cd["i"] < t["i_out"] for t in out): continue   # 13 Dec 2026: engine never doubles a held name
        i_in = cd["i"]; i_out = i_in + hold
        done = i_out < len(days)
        j = i_out if done else len(days) - 1
        r = C[cd["sym"]].iloc[j] / C[cd["sym"]].iloc[i_in] - 1 - 2 * COST
        b = C[bench].iloc[j] / C[bench].iloc[i_in] - 1 if bench in C.columns else np.nan
        out.append(dict(sym=cd["sym"], entry=days[i_in], exit=days[i_out] if done else None, i_in=i_in,
                        i_out=i_out if done else 10**9, ret=r, excess=r - b, usd=50000 * cd["w"] * r, w=cd["w"], why=cd["why"], gap=cd.get("gap", np.nan)))
    cols = ["sym", "entry", "exit", "i_in", "i_out", "ret", "excess", "usd", "w", "why", "gap"]
    return pd.DataFrame(out, columns=cols), cands


LAST_DAILY = None   # daily sleeve returns of the last report() (for the combined engine shadow in the scorecard)


def daily(t, C, cost=COST):
    """trades -> daily sleeve return on the whole account: w x stock return on held days (entry close .. exit close),
    cost w x COST on the entry and exit days."""
    r = pd.Series(0.0, index=C.index)
    if t is None or not len(t): return r
    R = C.pct_change()
    for _, x in t.iterrows():
        i0 = int(x.i_in); i1 = min(int(x.i_out), len(C.index) - 1)
        if i1 > i0: r.iloc[i0 + 1:i1 + 1] += x.w * R[x.sym].iloc[i0 + 1:i1 + 1].fillna(0).values
        r.iloc[i0] -= x.w * cost
        if int(x.i_out) < len(C.index): r.iloc[int(x.i_out)] -= x.w * cost
    return r


def report(px=None, releases=None, start=START, log=lambda *a: None):
    syms, p, pmap, rank = live_params()
    if releases is None:
        today = pd.Timestamp.now(tz="America/New_York").date()
        lb = max(6, (today - pd.Timestamp(start).date()).days + 3)
        releases = pead.load_releases(syms, today, log=log, lookback_days=lb)
    if px is None:
        import yfinance as yf
        px = yf.download(syms + ["SPY"], start=(pd.Timestamp(start) - pd.Timedelta(days=10)).date(),
                         auto_adjust=False, progress=False)
    O, C = px["Open"], px["Close"]
    t, cands = trades(O, C, releases, start, float(p.get("gap", 0.05)), float(p.get("w", 0.10)),
                      int(p.get("max_open", 5)), int(p.get("hold", 40)), p=p, pmap=pmap, rank=rank)
    global LAST_DAILY
    LAST_DAILY = daily(t, C)
    if C.index[-1] < pd.Timestamp(start):
        return f"PEAD shadow (EOD): starts {start} (no data yet)."
    s = (f"PEAD shadow (EOD, {len(syms)} names) since {start}: {len(cands)} reaction days seen, {len(t)} trades "
         f"({int(t['exit'].notna().sum()) if len(t) else 0} closed)")
    if len(t):
        s += (f", P&L {t['usd'].sum():+,.0f} USD on 50k, mean excess vs SPY {t['excess'].mean()*100:+.2f}%/trade"
              f"; {hedged_line(t)}.\n\n{decision_line(t, rank)}\n\n"
              + biggap_line(t) + "\n\n"
              + t[["sym", "entry", "exit", "w", "gap", "ret", "excess", "usd"]].assign(
                  gap=lambda d: (d.gap * 100).round(1), ret=lambda d: (d.ret * 100).round(2), excess=lambda d: (d.excess * 100).round(2),
                  usd=lambda d: d.usd.round(0)).to_markdown(index=False))
    else:
        s += "."
    near = [c for c in cands if not c["ok"] and "not today" not in c["why"]]
    if near:
        s += "\n\nNo-trade reaction days: " + "; ".join(f"{c['sym']} {c['day']}: {c['why']}" for c in near[-8:])
    return s


def biggap_line(t):
    """17 Dec 2026 (run N, research/mission/pead_gap10_long.md): forward check of the candidate 'strong = gap >= 10% only' (best group on
    the pead names 2004-26, +5..8% per 40 days; not better on the peadw names). Pure (tested)."""
    if t is None or not len(t) or "gap" not in t: return "big-gap check: no trades yet"
    big = t[t["gap"] >= 0.10]; rest = t[t["gap"] < 0.10]
    f = lambda x: f"{len(x)} trades, mean excess {x['excess'].mean()*100:+.2f}%" if len(x) else "0 trades"
    return f"big-gap check (candidate 'strong = gap >= 10%'): gap >= 10%: {f(big)}; gap 5-10%: {f(rest)} (judge after ~20 each)"


def hedged_line(t):
    """13 Dec 2026 (run G): forward check of open path 'PEAD hedged with short SPY' (research: better DD, wins 2 of 3 periods).
    Same trades, each with a same-size SPY short -> P&L = 50k x w x excess. Pure (tested)."""
    h = float((50000 * t["w"] * t["excess"]).sum())
    return f"if hedged with a same-size SPY short: P&L {h:+,.0f} USD (judge vs unhedged after ~20 closed trades)"


def decision_line(t, rank):
    """13 Dec 2026 (run G): status of the PEAD decision rules (research/mission/m4_engine_pit.md, pead_pit.md):
    pead+peadw off if mean excess <= +1% after ~20 closed trades; peadw off if flat (<= 0) after ~30. Pure (tested)."""
    if t is None or not len(t): return "PEAD decision rules: no trades yet (pead+peadw off if mean excess <= +1% after ~20 closed; peadw off if <= 0 after ~30)."
    c = t[t["exit"].notna()].copy()
    c["sleeve"] = [("peadw" if (rank or {}).get(x, 0) else "pead") for x in c["sym"]]
    parts = []
    for nm in ("pead", "peadw"):
        g = c[c.sleeve == nm]
        parts.append(f"{nm} {len(g)} closed" + (f", mean excess {g['excess'].mean()*100:+.2f}%" if len(g) else ""))
    n = len(c); m = c["excess"].mean() * 100 if n else 0.0
    w = c[c.sleeve == "peadw"]
    verdict = []
    if n >= 20: verdict.append("ALL PEAD: " + ("RULE HIT -> set off: true on pead+peadw" if m <= 1.0 else "keep"))
    if len(w) >= 30: verdict.append("peadw: " + ("RULE HIT -> set off: true" if w["excess"].mean() <= 0 else "keep"))
    return "PEAD decision rules: " + "; ".join(parts) + ". " + (" | ".join(verdict) if verdict else "too early (need 20 / 30 closed trades).")


def upcoming_table(rows, trading_days):
    """rows: [(release_ts, sym, sleeve), ...] -> markdown with the reaction day. Pure (tested)."""
    if not rows: return "No PEAD-universe earnings in the next days."
    out = ["| release (NY) | sym | sleeve | reaction day |", "|---|---|---|---|"]
    for ts, sym, sid in sorted(rows):
        rd = pead.reaction_day(pd.Timestamp(ts).to_pydatetime(), trading_days)
        out.append(f"| {pd.Timestamp(ts):%a %d %b %H:%M} | {sym} | {sid} | {rd:%a %d %b} |" if rd else f"| {pd.Timestamp(ts)} | {sym} | {sid} | ? |")
    return "\n".join(out)


def upcoming(days=8, workers=8):
    """next `days` calendar days of earnings releases in all PEAD sleeves (yfinance). Never raises."""
    try:
        import yfinance as yf
        from concurrent.futures import ThreadPoolExecutor
        cfg = json.load(open(CFG)); now = pd.Timestamp.now(tz="America/New_York")
        pairs = [(x, st["id"]) for st in cfg["strategies"] if st["kind"] == "pead" for x in st["symbols"]]
        def one(a):
            try:
                e = yf.Ticker(a[0]).get_earnings_dates(limit=4)
                if e is None or not len(e):            # 13 Dec 2026: yfinance silent miss (None, no error) -> one retry
                    import time as _t; _t.sleep(1); e = yf.Ticker(a[0]).get_earnings_dates(limit=4)
                if e is None: return []
                e = e[(e.index >= now.normalize()) & (e.index < now.normalize() + pd.Timedelta(days=days))]
                return [(t, a[0], a[1]) for t in e.index]
            except Exception:
                return []
        with ThreadPoolExecutor(workers) as ex:
            rows = [r for l in ex.map(one, pairs) for r in l]
        tdays = [d.date() for d in pd.bdate_range(now.normalize().tz_localize(None), periods=15)]
        return upcoming_table(rows, tdays)
    except Exception as e:
        return f"upcoming earnings failed: {e}"


if __name__ == "__main__":
    print(report(start=sys.argv[1] if len(sys.argv) > 1 else START, log=print))
