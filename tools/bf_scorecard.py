"""12 Dec 2026 (mission M4): forward scorecard of the 50k PAPER engine (bf_live) vs QQQ / SPY buy & hold.
Read-only: uses state/bf_ledger.json (virtual equity at each close), logs/bf_live/*_fills.csv and yfinance closes.
Sends NO orders and needs no keys. Output: logs/bf_scorecard.md
"""
import os, sys, json, glob
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = os.path.join(ROOT, "state/bf_ledger.json")
OUT = os.path.join(ROOT, "logs/bf_scorecard.md")
# what the research says each sleeve should do (research/mission/NOTES.md), to judge the forward test against
EXPECT = {
    "mrd": "unseen 2005-15: Sharpe 0.62, ~7%/yr, ~33% average exposure; 2016-26 fit: 23%/yr; per leg-trade (m1_mrd_trades.md): ~13 trades/month, hold ~1.6 days, win 60-69%, mean +0.2..0.5%, avg win +1.2..1.6% vs avg loss -1.2..-1.8% -> a month under 50% wins is normal noise",
    "pead": "107 names: +2.5..3.1% vs SPY per trade (40d); unseen names only ~+0.5..1% -> expect the low end; ~1-1.5 entries/month (2026 shadow: 18 in 11.5 months); size 10% strong (gap>=10% or beat>=10%), 5% weak; peadw (239 more names) strong only, shared 5 slots; 13 Dec point-in-time S&P membership check (pead_pit*.md): pead +0.4..1.6%/trade after survivorship, peadw ~0 since 2020; with later-removed S&P names added (pead_removed.md) PEAD is ~0 per trade since 2020 -> expect ~0..+1%/trade; drop peadw if flat after ~30 trades",
    "m4_rule": "mid-March 2027: PASS if fill-vs-close slippage <= 5 bp, live = EOD rule >= 90%, drawdown inside the band (core shadow line); research/mission/m4_decision_rule.md. Caveat (m4_band_highvol.md): starting with QQQ 21d vol > 35% (as on 13 Dec 2026, ~41-48%), 32% of 3-month windows broke -12.5% (8% overall) while the median 3-month return stayed +4% -> a band break this winter is a review, not proof the edge is gone",
    "rot": "TLT/IAU monthly momentum, 50%, ~2.4 switches/yr; alone Sharpe ~0.5-0.7, value = diversification",
    "tme": "VGLT 50% for the last 3 trading days of each month (from 28 Dec 2026): ~+10 bp/day in the window, ~+1.5..2%/yr of the account, 22 of 24 years positive but 2026 back-check negative; judge per year, not per month; research/mission/m3_tlt_monthend*.md; 17 Dec fading check (m3_tme_decay.md): 2022-26 only +15 bp/window (t 0.85), 2026 first losing year since 2004 -> expect ~+15 bp/window; REVIEW if the first 6 paper windows (Dec 2026-May 2027) sum < 0 (happens by chance ~1 in 3 times; switch off only if 12 windows to Nov 2027 sum < 0); per window (m3_tme_windows.md): win 65-68% until 2021, 58% since 2022, median +23..36 bp",
    "auct": "SHORT SPTL 50% from day -5 to the 30y auction day (from 6 Jan 2027), ~13 trades/yr: ~-6 bp/day for long bonds in the window vs ~+3 otherwise -> ~+0.5..1%/yr of the account, value = diversifier (Sharpe +0.05..0.17 next to core); research/mission/m3_auction_*.md; 17 Dec per-window check 2010-26 (m3_auct_recent.md): mean +20..31 bp/window in every era but median ~+5 bp and only ~50% of windows win (a few big windows carry it) -> judge on 12+ months, not on single windows",
    "yield_futures": "M7 shadow, no orders: auct on 30Y + tme on 5YY yield futures, 1 contract each: 2006-26 ~+620 USD/yr, ~+25 USD per window on average, sd ~100 per window, 20/21 years up, worst year -236 (contract picked after looking -> expect less); judge after ~3 months of windows; daily path max DD -830 USD (Nov 2023), so 1 contract each needs ~3,300 USD, 5YY month-end alone ~2,600 (research/mission/m7_path_risk.md)",
    "engine": "MRD + 0.5 ROT + PEAD (pead+peadw) + tme + auct 2005-26 backtest: 1 month p10 -3.2%, median +2.4%, p90 +8.5%, 72% of months up; Sharpe 1.17 / 1.67 / 1.54 (2005-12 / 13-19 / 20-26; 2016-26 MRD is fit period -> expect less); research/mission/m4_engine_auct.md; live-code replay 2023-26 (in-sample): 48.5%/yr uncapped, ~41%/yr with the 1.9x cap, Sharpe 1.57, DD -23% (m4_replay_pnl.md, m4_gross_cap.md); 13 Dec honest base WITHOUT PEAD (point-in-time PEAD ~0, m4_engine_pit.md): month p10 -2.3%, median +1.5%, p90 +6.3%, Sharpe 1.34/1.34/1.60",
}


def load_fills(start):
    rows = []
    for f in sorted(glob.glob(os.path.join(ROOT, "logs/bf_live/*_fills.csv"))):
        day = os.path.basename(f)[:10]
        if day < start: continue
        try: d = pd.read_csv(f)
        except Exception: continue
        if not len(d): continue
        d["day"] = day
        d["sid"] = d["cid"].astype(str).str.split("-").str[1]
        rows.append(d)
    if not rows: return pd.DataFrame(columns=["day", "sid", "sym", "side", "qty", "px", "cid"])
    return pd.concat(rows, ignore_index=True)


def round_trips(fills):
    """FIFO per symbol across days: a trip closes when the running position returns to 0. Sleeve = sid of the entry."""
    out = []
    for sym, g in fills.sort_values(["day", "cid"]).groupby("sym", sort=False):
        pos = 0.0; cash = 0.0; sid = None; d0 = None
        for _, r in g.iterrows():
            q = float(r.qty) * (1 if r.side == "buy" else -1)
            if pos == 0: sid = r.sid; d0 = r.day; cash = 0.0
            pos += q; cash -= q * float(r.px)
            if abs(pos) < 1e-9:
                out.append(dict(sleeve=sid, sym=sym, entry=d0, exit=r.day, pnl=round(cash, 2))); pos = 0.0
    return pd.DataFrame(out, columns=["sleeve", "sym", "entry", "exit", "pnl"])


def slippage(fills, closes=None):
    """Signed bp of each fill vs that day's official close (yfinance unadjusted). closes: optional DataFrame day x sym (tests)."""
    if not len(fills): return None
    f = fills.copy(); f["sleeve"] = f["sid"]
    if closes is None:
        try:
            import yfdl   # 17 Dec 2026 (run J): retries if yfinance drops a symbol
            c = yfdl.full(sorted(f.sym.unique()), start=min(f.day), end=str(pd.Timestamp(max(f.day)) + pd.Timedelta(days=3))[:10],
                          auto_adjust=False)["Close"]
            if isinstance(c, pd.Series): c = c.to_frame(f.sym.iloc[0])
            c.index = c.index.strftime("%Y-%m-%d"); closes = c
        except Exception as e:
            print("close download failed", e); return None
    f["close"] = [closes.at[d, s] if d in closes.index and s in closes.columns else np.nan for d, s in zip(f.day, f.sym)]
    f = f.dropna(subset=["close"])
    f["bp"] = np.where(f.side == "buy", 1, -1) * (f.px.astype(float) / f.close - 1) * 1e4
    return f[["day", "sleeve", "sym", "side", "px", "close", "bp"]]


def mrd_live_signals(start):
    """Parse the engine's MRD decision lines: {(day, sym): (ibs, rsi, buy)} (first decision of the day)."""
    import re
    out = {}
    pat = re.compile(r"MRD (\w+): IBS ([\d.]+) RSI2 (\d+) [<>]SMA200 -> (BUY|no)")
    for f in sorted(glob.glob(os.path.join(ROOT, "logs/bf_live/*.log"))):
        day = os.path.basename(f)[:10]
        if day < start: continue
        for line in open(f, errors="ignore"):
            m = pat.search(line)
            if m and (day, m.group(1)) not in out:
                out[(day, m.group(1))] = (float(m.group(2)), float(m.group(3)), m.group(4) == "BUY")
    return out


def pead_live_gaps(start):
    """13 Dec 2026: parse the engine's PEAD decision lines that carry a gap: {(day, sym): (gap_pct, buy)} (first of the day).
    The engine's gap = first IEX 5-min bar open / previous close; research used the official daily open."""
    import re
    out = {}
    pat = re.compile(r"PEAD (\w+): (?:CATCH-UP \(engine missed [\d-]+\): )?gap ([+-][\d.]+)%.* -> (BUY|no)")
    for f in sorted(glob.glob(os.path.join(ROOT, "logs/bf_live/*.log"))):
        day = os.path.basename(f)[:10]
        if day < start: continue
        for line in open(f, errors="ignore"):
            m = pat.search(line)
            if m and "CATCH-UP" not in line and (day, m.group(1)) not in out:
                out[(day, m.group(1))] = (float(m.group(2)), m.group(3) == "BUY")
    return out


def pead_gap_check(live, daily=None, gap_min=5.0):
    """Live (IEX first bar) gap vs official open gap (yfinance, unadjusted); flags days where they fall on different sides of 5%."""
    if not live: return None
    syms = sorted({s for _, s in live})
    if daily is None:
        import yfinance as yf
        daily = {}
        for s in syms:
            d = yf.download(s, period="6mo", auto_adjust=False, progress=False)
            d.columns = d.columns.get_level_values(0); d.index = d.index.strftime("%Y-%m-%d"); daily[s] = d
    rows = []
    for (day, s), (g, buy) in sorted(live.items()):
        d = daily.get(s)
        if d is None or day not in d.index: continue
        i = list(d.index).index(day)
        if i < 1: continue
        eg = (float(d["Open"].iloc[i]) / float(d["Close"].iloc[i - 1]) - 1) * 100
        rows.append(dict(day=day, sym=s, live_gap=g, official_gap=round(eg, 2), diff_pp=round(g - eg, 2), live=("BUY" if buy else "no"),
                         same_side=(g >= gap_min) == (eg >= gap_min)))
    return pd.DataFrame(rows)


def mrd_signal_check(live, daily=None):
    """Compare live 15:50 MRD decisions with the end-of-day rule (what the backtest trades). daily: {sym: DataFrame Open/High/Low/Close}."""
    if not live: return None
    syms = sorted({s for _, s in live})
    if daily is None:
        import yfinance as yf
        daily = {}
        for s in syms:
            d = yf.download(s, period="2y", auto_adjust=False, progress=False)
            d.columns = d.columns.get_level_values(0); d.index = d.index.strftime("%Y-%m-%d"); daily[s] = d
    rows = []
    for (day, s), (ibs, rsi, buy) in sorted(live.items()):
        d = daily.get(s)
        if d is None or day not in d.index: continue
        c = d["Close"].loc[:day]; h, l = float(d.at[day, "High"]), float(d.at[day, "Low"]); cl = float(c.iloc[-1])
        e_ibs = (cl - l) / (h - l) if h > l else 0.5
        dd = c.diff(); up = dd.clip(lower=0).ewm(alpha=0.5, adjust=False).mean(); dn = (-dd.clip(upper=0)).ewm(alpha=0.5, adjust=False).mean()
        e_rsi = float(100 - 100 / (1 + up.iloc[-1] / dn.iloc[-1])) if dn.iloc[-1] > 0 else 100.0
        e_buy = e_ibs < 0.3 or (e_rsi < 20 and cl > c.iloc[-200:].mean())
        rows.append(dict(day=day, sym=s, live_ibs=ibs, eod_ibs=round(e_ibs, 2), live_rsi=rsi, eod_rsi=round(e_rsi), live=("BUY" if buy else "no"),
                         eod=("BUY" if e_buy else "no"), match=buy == e_buy))
    return pd.DataFrame(rows)


def bench(start, days):
    try:
        import yfdl   # 17 Dec 2026 (run J): retries if yfinance drops a symbol
        px = yfdl.close(["QQQ", "SPY"], start=pd.Timestamp(start) - pd.Timedelta(days=7))
        px.index = px.index.strftime("%Y-%m-%d")
        return px
    except Exception as e:
        print("benchmark download failed", e); return None


def stats(eq):
    r = eq.pct_change().dropna()
    dd = float((eq / eq.cummax() - 1).min() * 100)
    sh = float(r.mean() / r.std() * 252 ** .5) if len(r) > 5 and r.std() > 0 else float("nan")
    return float((eq.iloc[-1] / eq.iloc[0] - 1) * 100), dd, sh


def combined_shadow(core_r, pead_r, start=None):
    """12 Dec 2026 pm: core (MRD + 0.5 ROT) + PEAD sleeve daily returns -> one forward line on 50k."""
    if core_r is None or not len(core_r): return "Engine shadow: no data yet."
    r = core_r.copy()
    if pead_r is not None and len(pead_r): r = r.add(pead_r.reindex(r.index).fillna(0), fill_value=0)
    eq = (1 + r).cumprod(); dd = ((eq / eq.cummax()) - 1).min()
    return (f"Engine shadow since {r.index[0]:%Y-%m-%d} ({len(r)} days): {(eq.iloc[-1]-1)*100:+.2f}% = {50000*(eq.iloc[-1]-1):+,.0f} USD on 50k, "
            f"max DD {dd*100:.1f}%.")


def bond_regime(yields, n=63):
    """12 Dec 2026 (research/mission/m3_tme_regime2.md, m3_auct_regime.md): both bond-calendar sleeves (tme, auct) earned
    about twice as much after the 5y yield FELL over the prior ~3 months. Not a trading filter (failed the engine test),
    only the expectation for the next windows. yields: pd.Series of daily 5y yields in percent. -> (change_bp, text)."""
    y = yields.dropna()
    if len(y) <= n: return None, "bond regime: not enough data"
    ch = float((y.iloc[-1] - y.iloc[-1 - n]) * 100)
    if ch <= 0:
        return ch, f"bond regime: 5y yield {ch:+.0f} bp over {n} days (falling) -> tme/auct historically strongest (~-5 bp per month-end window)"
    return ch, f"bond regime: 5y yield {ch:+.0f} bp over {n} days (rising) -> expect a weak tme/auct edge (~-1..-3 bp per month-end window, like 2026)"


def mrd_autocorr(closes, n=252):
    """13 Dec 2026 (research/mission/m1_ndx_1986.md): the dip rule only works when daily index returns mean-revert. Nasdaq-100
    lag-1 autocorrelation was +0.1..+0.3 in 1986-94 (MRD lost 10-38%/yr) and <= 0 in most years since 1998 (MRD positive);
    same-year corr(autocorr, MRD result) -0.79. As a GATE it failed (2016-26 Sharpe 1.14 -> 0.86), so this is an alarm only.
    closes: daily QQQ closes (pd.Series). -> (autocorr or None, text)."""
    r = closes.dropna().pct_change().dropna()
    if len(r) < n: return None, "MRD autocorr: not enough data"
    ac = float(r.iloc[-n:].autocorr(1))
    if ac > 0.10: verdict = "ALARM: trending like 1986-94 (MRD lost money then) -> review MRD"
    elif ac > 0.0: verdict = "slightly positive -> expect a weak MRD year (US market 1927-98: dip signals with autocorr 0..+0.10 still lost money, m1_rsi2_1927.md)"
    else: verdict = "mean-reverting -> normal MRD conditions"
    return ac, f"MRD autocorr: QQQ lag-1 daily autocorrelation over {n} days {ac:+.2f} -> {verdict}"


def auct_horizon(dates, today, warn_days=45):
    """13 Dec 2026: the auct sleeve trades only auctions in research/brute/auctions_30y.json (+ TreasuryDirect 'upcoming',
    which lists a 30y auction only ~1 week ahead = too late for the day -5 entry). Warn early so a worker refreshes the file
    (tools/auction_dates.py / Treasury tentative schedule). dates: iterable of ISO strings. -> (days_ahead or None, text)."""
    from datetime import date as _d
    fut = sorted(_d.fromisoformat(x) for x in dates if _d.fromisoformat(x) > today)
    if not fut: return None, "auct date list: NO future 30y auction dates -> sleeve idle; refresh research/brute/auctions_30y.json NOW"
    n = (fut[-1] - today).days
    txt = f"auct date list: last known 30y auction {fut[-1]} ({n} days ahead, {len(fut)} left)"
    return n, txt + (" -> WARNING: refresh research/brute/auctions_30y.json from the Treasury tentative schedule" if n < warn_days else " -> OK")


# 12 Dec 2026: sleeve Sharpe by macro regime (research/mission/m3_mrd_macro_regime.md, m3_rot_macro_regime.md, m3_tme_inflation.md,
# m3_tme_qe.md). Expectation only, never a trading filter.
REGIME_SHARPE = {"mrd": {"cpi": (0.80, 1.28, 0.55), "bs": (1.36, 0.64, 1.13)},
                 "rot": {"cpi": (0.15, 1.09, 0.58), "bs": (0.45, 0.46, 0.98)}}


def macro_regime(cpi, walcl):
    """cpi: monthly CPI index (pd.Series), walcl: weekly Fed balance sheet. -> text with the regime and the historical sleeve
    Sharpe in it. CPI y/y buckets < 2% / 2-3% / > 3%; balance sheet 13-week change > +1% / within 1% / < -1%."""
    c = cpi.dropna(); w = walcl.dropna()
    if len(c) < 13 or len(w) < 14: return "macro regime: not enough data"
    yoy = float(c.iloc[-1] / c.iloc[-13] - 1); bs = float(w.iloc[-1] / w.iloc[-14] - 1)
    ci = 0 if yoy < 0.02 else (1 if yoy <= 0.03 else 2); bi = 0 if bs > 0.01 else (1 if bs >= -0.01 else 2)
    cl = ("low", "normal", "high")[ci]; bl = ("growing", "flat", "shrinking")[bi]
    m, r = REGIME_SHARPE["mrd"], REGIME_SHARPE["rot"]
    return (f"macro regime: CPI y/y {yoy*100:.1f}% ({cl}), Fed balance sheet {bs*100:+.1f}% over 13 weeks ({bl}) -> historical Sharpe "
            f"MRD {m['cpi'][ci]:.2f}/{m['bs'][bi]:.2f}, ROT {r['cpi'][ci]:.2f}/{r['bs'][bi]:.2f} (by CPI / by balance sheet); "
            f"tme works in every regime (t <= -2.4); engine core {ENGINE_REGIME.get((ci, bi), ENGINE_REGIME['all'])}")


NYSE_HOLIDAYS = ["2026-12-25", "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18", "2027-07-05",
                 "2027-09-06", "2027-11-25", "2027-12-24",
                 "2028-01-17", "2028-02-21", "2028-04-14", "2028-05-29", "2028-06-19", "2028-07-04", "2028-09-04", "2028-11-23", "2028-12-25"]   # 2028: NYSE/ICE release 23 Dec 2025 (no New Year holiday 2028)
NYSE_HOLIDAYS = [__import__("datetime").date.fromisoformat(x) for x in NYSE_HOLIDAYS]


# 12 Dec 2026 (research/mission/m4_engine_regime.md): engine core (MRD + 0.5 ROT + 0.5 tme + 0.5 auct) Sharpe 2006-26 by regime
ENGINE_REGIME = {"all": "Sharpe 1.42 over 2006-26 (no regime-specific number)",
                 (2, 1): "Sharpe only 0.28 in this exact regime (CPI > 3% + flat balance sheet, ~2 yrs of days, month median +0.5%) -> weak months are normal here",
                 (2, 0): "Sharpe ~1.1 with CPI > 3%", (2, 2): "Sharpe ~1.1 with CPI > 3%"}


def run_coverage(recorded_days, start, today, holidays=()):
    """13 Dec 2026: NYSE weekdays since start (excl. given holidays, up to yesterday or today after 16:05 NY) on which the engine
    did NOT record a day in the ledger -> missed runs (workflow off, late crons). -> (n_missed, text)."""
    from datetime import date as _d
    t = _d.fromisoformat(str(today)); s = _d.fromisoformat(str(start))
    want = [d.date() for d in pd.bdate_range(s, t) if d.date() not in set(holidays)]
    have = {_d.fromisoformat(str(x)) for x in recorded_days}
    miss = [d for d in want if d not in have]
    if not want: return 0, "engine runs: nothing to check yet"
    txt = f"engine runs: {len(want) - len(miss)} of {len(want)} trading days recorded"
    if miss: txt += f" -> MISSED {len(miss)}: {', '.join(str(d) for d in miss[-8:])}{' ...' if len(miss) > 8 else ''} (workflow off or late start; core shadow keeps the record)"
    return len(miss), txt


def cap_trims(log_lines):
    """13 Dec 2026 (research/mission/m4_gross_cap*.md): entries shrunk by the 1.9x gross cap, parsed from bf_live log lines
    'gross cap 1.9x: <sid> <sym> notional A -> B'. Research 2006-26: the cap costs ~3%/yr in 2006-15, ~0 since 2016,
    mostly by trimming MRD. -> (table DataFrame or None, text)."""
    import re
    rx = re.compile(r"gross cap [0-9.]+x: (\S+) (\S+) notional ([0-9,]+) -> ([0-9,]+)")
    rows = []
    for ln in log_lines:
        m = rx.search(ln)
        if m:
            a, b = float(m.group(3).replace(",", "")), float(m.group(4).replace(",", ""))
            rows.append(dict(sleeve=m.group(1), sym=m.group(2), wanted=a, got=b, cut=a - b, skipped=b <= 0))
    if not rows: return None, "gross cap: no entry trimmed so far"
    d = pd.DataFrame(rows)
    t = d.groupby("sleeve").agg(trims=("cut", "size"), skipped=("skipped", "sum"), cut_usd=("cut", "sum"), wanted_usd=("wanted", "sum")).reset_index()
    t["cut_pct"] = (100 * t.cut_usd / t.wanted_usd).round(0)
    return t, f"gross cap: {len(d)} entries trimmed ({int(d.skipped.sum())} skipped), {d.cut.sum():,.0f} USD of {d.wanted.sum():,.0f} wanted (research: ~3%/yr cost 2006-15, mostly MRD)"


def sleeve_calendar(today, auct_dates, holidays=(), n=30):
    """13 Dec 2026: the next n trading days' planned calendar trades, from the engine's own date functions (bf_live.tom_dates /
    auct_window): ROT decision (last trading day), tme buy (4th-last) / sell (last), auct short (day -5) / cover (auction day).
    -> text lines. Holidays: NYSE list above (half days still trade)."""
    from datetime import date as _d, timedelta as _td
    import bf_live
    e = bf_live.Engine.__new__(bf_live.Engine)
    t0 = _d.fromisoformat(str(today))
    tds = [d.date() for d in pd.bdate_range(t0 - _td(days=10), t0 + _td(days=n * 2 + 40)) if d.date() not in set(holidays)]
    ad = sorted(_d.fromisoformat(str(x)) for x in auct_dates)
    out = []
    for d in [x for x in tds if x >= t0][:n]:
        ev = []
        md = [x for x in tds if (x.year, x.month) == (d.year, d.month)]
        if d == md[-1]: ev.append("ROT month-end decision (TLT/IAU/cash)")
        go, ex = e.tom_dates(d, tds, pre=4, post=0)
        if go: ev.append(f"tme BUY VGLT (sell {ex})")
        if md and d == md[-1]: ev.append("tme SELL VGLT")
        g2, a, late = e.auct_window(d, tds, ad, 5)
        if g2 and not late: ev.append(f"auct SHORT SPTL (30y auction {a})")
        if d in ad: ev.append("auct COVER SPTL (auction day)" + (" -> rolls if the next window starts" if any(0 < (x - d).days <= 10 for x in ad) else ""))
        if ev: out.append(f"- {d} ({d:%a}): " + "; ".join(ev))
    return "\n".join(out) if out else "no calendar trades in the next %d trading days" % n


def main():
    L = json.load(open(LEDGER))
    start = L.get("start_date") or "2026-12-11"; v0 = float(L.get("start_equity") or 50000)
    ec = pd.Series({d: float(v) for d, v in sorted(L.get("equity_close", {}).items()) if d >= start})
    days = list(ec.index)
    lines = [f"# Paper engine forward scorecard (virtual 50k)\n",
             f"_Built by tools/bf_scorecard.py from the repo ledger + fill logs; benchmarks from yfinance. Start {start}._\n"]
    if not len(ec):
        lines.append("No closed days yet.\n"); open(OUT, "w").write("\n".join(lines)); print("\n".join(lines)); return
    ret, dd, sh = stats(ec.reset_index(drop=True))
    tab = [dict(what="Paper engine", ret_pct=round(ret, 2), max_dd_pct=round(dd, 2), sharpe=round(sh, 2) if sh == sh else None,
                last=round(float(ec.iloc[-1]), 2))]
    px = bench(start, days)
    if px is not None:
        for s in ["QQQ", "SPY"]:
            b = px[s].reindex(days).dropna()   # base = close of the start day (the virtual account starts that afternoon)
            if len(b) >= 2:
                r_, d_, s_ = stats(b.reset_index(drop=True) / b.iloc[0] * v0)
                tab.append(dict(what=f"{s} buy & hold", ret_pct=round(r_, 2), max_dd_pct=round(d_, 2), sharpe=round(s_, 2) if s_ == s_ else None,
                                last=round(float(b.iloc[-1] / b.iloc[0] * v0), 2)))
    lines.append(f"Trading days: {len(ec)} (last {days[-1]})\n")
    try:   # 13 Dec 2026: missed engine days (NYSE holidays from Alpaca are not available here -> fixed list)
        from datetime import datetime as _dt
        from zoneinfo import ZoneInfo as _Z
        _now = _dt.now(_Z("America/New_York")); _upto = _now.date() if _now.hour * 60 + _now.minute >= 16 * 60 + 5 else (_now - pd.Timedelta(days=1)).date()
        lines.append(run_coverage(ec.index, start, _upto, NYSE_HOLIDAYS)[1] + "\n")
    except Exception as e:
        lines.append(f"run coverage failed: {e}\n")
    lines.append(pd.DataFrame(tab).to_markdown(index=False) + "\n")
    lines.append("Sharpe needs months of data; under ~60 days it is noise. Judge the trade counts and per-trade P&L first.\n")
    rt = round_trips(load_fills(start))
    lines.append("## Closed trades by sleeve\n")
    if len(rt):
        by = rt.groupby("sleeve").agg(trades=("pnl", "size"), pnl=("pnl", "sum"), avg=("pnl", "mean"), wins=("pnl", lambda x: int((x > 0).sum()))).reset_index()
        lines.append(by.round(2).to_markdown(index=False) + "\n")
        lines.append("Last 15 trades:\n\n" + rt.tail(15).to_markdown(index=False) + "\n")
    else:
        lines.append("None yet.\n")
    fills = load_fills(start)
    lines.append("## Fill vs official close (the backtests trade AT the close)\n")
    sl = slippage(fills)
    if sl is not None and len(sl):
        lines.append("bp > 0 = worse than the close (paid more on a buy / got less on a sell). 10 bp per MRD entry would cut the unseen Sharpe 0.65 -> 0.24 (research/mission/m1_exec_1550.md).\n")
        lines.append(sl.groupby(["sleeve", "side"]).agg(fills=("bp", "size"), mean_bp=("bp", "mean"), median_bp=("bp", "median")).round(1).reset_index().to_markdown(index=False) + "\n")
    else:
        lines.append("No fills yet.\n")
    try:
        ll = []
        for f in sorted(glob.glob(os.path.join(ROOT, "logs/bf_live/*.log"))):
            if os.path.basename(f)[:10] >= start: ll += open(f).read().splitlines()
        ct, ctxt = cap_trims(ll)
        lines.append(ctxt + "\n")
        if ct is not None: lines.append(ct.round(0).to_markdown(index=False) + "\n")
    except Exception as e:
        lines.append(f"gross cap check failed: {e}\n")
    od = L.get("open_daily", {})
    lines.append("## Open positions (ledger)\n")
    lines.append((pd.DataFrame([dict(sym=k, **v) for k, v in od.items()]).to_markdown(index=False) if od else "None.") + "\n")
    lines.append("## MRD live 15:50 decision vs end-of-day rule (bug / timing check)\n")
    try:
        chk = mrd_signal_check(mrd_live_signals(start))
        if chk is not None and len(chk):
            lines.append(f"Agreement {chk.match.mean():.0%} over {len(chk)} symbol-days (research: ~94% expected at 15:50).\n")
            lines.append(chk.tail(15).to_markdown(index=False) + "\n")
        else:
            lines.append("No MRD decisions logged yet.\n")
    except Exception as e:
        lines.append(f"check failed: {e}\n")
    lines.append("## PEAD live gap (IEX first bar) vs official open gap (data check)\n")
    try:
        pg = pead_gap_check(pead_live_gaps(start))
        if pg is not None and len(pg):
            lines.append(f"{len(pg)} decisions; mean |diff| {pg.diff_pp.abs().mean():.2f} pp; same side of 5%: {pg.same_side.mean():.0%}.\n")
            lines.append(pg.tail(15).to_markdown(index=False) + "\n")
        else:
            lines.append("No PEAD gap decisions logged yet.\n")
    except Exception as e:
        lines.append(f"check failed: {e}\n")
    lines.append("## IBKR option D shadow (no orders; the real-money candidate)\n")
    try:
        import optd_shadow
        lines.append(optd_shadow.report() + "\n")
    except Exception as e:
        lines.append(f"shadow failed: {e}\n")
    try:   # 12 Dec 2026: what Felix would type into IBKR if today were month-end (fresh 1,000 EUR; tools/optd_ticket.py)
        import optd_ticket
        lines.append(optd_ticket.report(1000.0, preview=True) + "\n")
        # 13 Dec 2026 (run G): same with IBKR fractional shares (XNAS/IS04/4GLD/XEON) - on target, ~no idle cash
        lines.append("Fractional version (needs IBKR 'Trade in Fractions' permission):\n\n" + optd_ticket.report(1000.0, preview=True, frac=True) + "\n")
    except Exception as e:
        lines.append(f"ticket preview failed: {e}\n")
    lines.append("## IBKR CFD engine shadow (M7 candidate from ~3k USD; research/mission/m7_cfd_engine.md)\n")
    try:   # 13 Dec 2026: MRD-QQQ + tme/auct on TLT as IBKR US-ETF CFDs, MOC fills, 3,000 USD
        import cfd_shadow
        lines.append(cfd_shadow.report() + "\n")
    except Exception as e:
        lines.append(f"cfd shadow failed: {e}\n")
    lines.append("## Watch-list shadow (near-miss research rules, frozen 12 Dec 2026; out-of-sample record)\n")
    try:
        import watch_shadow
        lines.append(watch_shadow.report() + "\n")
        lines.append(watch_shadow.mrd_cor1m_line() + "\n")
        lines.append(watch_shadow.etp_pc_line() + "\n")
    except Exception as e:
        lines.append(f"watch shadow failed: {e}\n")
    lines.append("## IBKR basket shadow (possible real-money MRD route from ~5k USD; research/mission/m7_mrd_basket.md)\n")
    try:
        import basket_shadow
        lines.append(basket_shadow.report() + "\n")
    except Exception as e:
        lines.append(f"basket shadow failed: {e}\n")
    lines.append("## Core shadow from end-of-day data (keeps the record when the engine misses days)\n")
    try:
        import core_shadow
        lines.append(core_shadow.report() + "\n")
    except Exception as e:
        lines.append(f"core shadow failed: {e}\n")
    lines.append("## PEAD shadow from end-of-day data (same rules as the engine; entry at the close)\n")
    try:
        import pead_shadow
        lines.append(pead_shadow.report() + "\n")
    except Exception as e:
        lines.append(f"PEAD shadow failed: {e}\n")
    lines.append("## Engine shadow = core + PEAD shadows (what the whole paper engine would have made from EOD data)\n")
    try:
        import core_shadow, pead_shadow
        lines.append(combined_shadow(core_shadow.LAST_R, pead_shadow.LAST_DAILY) + "\n")
    except Exception as e:
        lines.append(f"combined shadow failed: {e}\n")
    lines.append("## Calendar sleeves: planned trades in the next 30 trading days (engine date logic; MRD/PEAD are signal-driven)\n")
    try:
        _ad = json.load(open(os.path.join(ROOT, "research/brute/auctions_30y.json")))["dates"]
        lines.append(sleeve_calendar(pd.Timestamp.now(tz="America/New_York").date(), _ad, NYSE_HOLIDAYS) + "\n")
    except Exception as e:
        lines.append(f"calendar failed: {e}\n")
    lines.append("## PEAD: earnings in the next 8 days (both sleeves; holidays not removed from reaction days)\n")
    try:
        import pead_shadow
        lines.append(pead_shadow.upcoming() + "\n")
    except Exception as e:
        lines.append(f"upcoming failed: {e}\n")
    lines.append("## Treasury auction short (auct): next windows\n")
    try:
        import auction_dates
        from datetime import date as _date
        lines.append(auction_dates.next_windows(_date.today()) + "\n")
        lines.append(auct_horizon(json.load(open(os.path.join(ROOT, "research/brute/auctions_30y.json")))["dates"], _date.today())[1] + "\n")
    except Exception as e:
        lines.append(f"auction windows failed: {e}\n")
    try:
        import yfinance as _yf
        _fv = _yf.download("^FVX", period="9mo", progress=False, auto_adjust=False)["Close"].squeeze()
        lines.append(bond_regime(_fv)[1] + "\n")
    except Exception as e:
        lines.append(f"bond regime failed: {e}\n")
    try:   # 13 Dec 2026: MRD regime alarm (daily autocorrelation)
        import yfinance as _yf2
        lines.append(mrd_autocorr(_yf2.download("QQQ", period="2y", progress=False, auto_adjust=True)["Close"].squeeze())[1] + "\n")
    except Exception as e:
        lines.append(f"MRD autocorr failed: {e}\n")
    try:   # 12 Dec 2026: macro regime expectation line (FRED CPI + Fed balance sheet)
        import io as _io, urllib.request as _u
        _f = lambda sid: pd.read_csv(_io.StringIO(_u.urlopen(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}", timeout=30).read().decode()), index_col=0).iloc[:, 0].apply(pd.to_numeric, errors="coerce")
        lines.append(macro_regime(_f("CPIAUCSL"), _f("WALCL")) + "\n")
    except Exception as e:
        lines.append(f"macro regime failed: {e}\n")
    lines.append("## M7 candidate (NO orders): bond-calendar trades on Micro 30Y yield futures, next tickets\n")
    try:
        import yield_ticket
        lines.append(yield_ticket.report(n=4) + "\n")
    except Exception as e:
        lines.append(f"yield tickets failed: {e}\n")
    lines.append("## MRD watch levels for the next session\n")
    try:
        import mrd_levels
        lines.append(mrd_levels.report().split("\n", 2)[2] + "\n")
    except Exception as e:
        lines.append(f"levels failed: {e}\n")
    lines.append("## What the research expects\n")
    for k, v in EXPECT.items(): lines.append(f"- {k}: {v}")
    open(OUT, "w").write("\n".join(lines) + "\n"); print("\n".join(lines))


if __name__ == "__main__":
    main()
