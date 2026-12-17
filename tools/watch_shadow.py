"""12 Dec 2026 (mission M3/M4): forward SHADOW of WATCH-list rules (research that came close but failed the pass rule).
No orders, no keys, end-of-day data only. Each rule is frozen here so that 2027 data is a true out-of-sample check.
  ung_thu : SHORT UNG from Wednesday close to Thursday close (gas storage report day; research/mission/m3_ung_thursday.md)
  reit_me : LONG 50/50 VNQ + PFF over the last 3 trading days of each month (research/mission/m3_monthend_proxies.md)
  tip_me  : LONG TIP over the last 3 trading days of each month (nearest-miss add-on, research/mission/m3_tme_tip_mbb.md)
  fomc_safe: LONG 50/50 GLD + TLT from the close 2 days before an FOMC decision day to that day's close (added 13 Dec 2026,
             research/mission/m3_fomc_gold.md; dates = Fed calendar, federalreserve.gov/monetarypolicy/fomccalendars.htm)
  tlt_buyback: LONG TLT close-to-close on Treasury long-end buyback operation days (buckets 10-20Y, 20-30Y and the TIPS
             buckets 10-30Y / 7.5-30Y, same set as the research) (fiscaldata buybacks_operations, the
             schedule is posted ahead), added 17 Dec 2026 (research/mission/m3_buyback.md: +11 bp vs -0.6, t 1.3, 77 ops 2024-26)
  gld_posthol: LONG GLD close-to-close on the first trading day after a weekday market closure (holiday), added 17 Dec 2026
             (research/mission/m3_postholiday.md: +51 / +18 bp vs +7 / +2 other days, t 2.3 / 1.7; WATCH since 13 Dec)
Cost 0.03% per side. Output: one line per rule (trades, mean bp per trade, total %), used by tools/bf_scorecard.py."""
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

START = "2026-12-14"
COST = 0.0003
SYMS = ["UNG", "VNQ", "PFF", "TIP", "GLD", "TLT"]
# FOMC statement days (2nd meeting day), official 2027 calendar fetched 13 Dec 2026. Refresh when the 2028 calendar is out.
# 17 Dec 2026 (run K): Fed release 12 Nov 2026 (revised 2027 schedule): the 26-27 Oct 2027 meeting is a strategy meeting with NO
# policy decision announced -> 2027-10-27 removed (fomc_safe trades INTO decisions only). Last 2027 meeting 16-17 Nov (no December).
FOMC = ["2027-01-27", "2027-03-17", "2027-04-28", "2027-06-09", "2027-07-28", "2027-09-15", "2027-11-17",
        "2028-01-26"]   # first 2028 meeting (25-26 Jan) from the same 12 Nov 2026 release; add the rest when the Fed posts 2028


def last_n_mask(idx, n=3):
    ym = idx.to_period("M")
    rank = pd.Series(1, index=idx).groupby(ym).cumsum(); cnt = pd.Series(1, index=idx).groupby(ym).transform("sum")
    return ((cnt - rank) < n).values


def trades(C, start=START, buyback_days=None):
    """dict rule -> Series of per-trade returns (indexed by exit day), only trades whose exit is after start.
    Month-end rules only count FINISHED months (the last 3 days of a running month are unknown until it ends)."""
    out = {}
    R = C.pct_change()
    if "UNG" in C:
        u = R["UNG"].dropna(); thu = u[(u.index.weekday == 3)]
        prev_is_wed = [u.index[u.index.get_loc(d) - 1].weekday() == 2 if u.index.get_loc(d) > 0 else False for d in thu.index]
        out["ung_thu"] = (-thu[prev_is_wed] - 2 * COST)
    for name, legs in (("reit_me", ["VNQ", "PFF"]), ("tip_me", ["TIP"])):
        if not all(s in C for s in legs): continue
        r = R[legs].mean(axis=1).dropna(); m = last_n_mask(r.index)
        win = r[m]; g = win.groupby(win.index.to_period("M"))
        tr = g.apply(lambda x: (1 + x).prod() - 1) - 2 * COST
        tr.index = g.apply(lambda x: x.index[-1]).values
        cur = r.index[-1].to_period("M")
        tr = tr[[d.to_period("M") < cur or d == r.index[-1] and (r.index[-1] + pd.offsets.BDay(1)).month != r.index[-1].month for d in tr.index]]
        out[name] = tr
    if all(s in C for s in ("GLD", "TLT")):
        c2 = C[["GLD", "TLT"]].dropna(); r2 = (c2 / c2.shift(2) - 1).mean(axis=1)
        days = [pd.Timestamp(d) for d in FOMC if pd.Timestamp(d) in r2.index]
        out["fomc_safe"] = (r2.loc[days] - 2 * COST) if days else pd.Series(dtype=float, index=pd.DatetimeIndex([]))
    if "GLD" in C:
        g = C["GLD"].dropna(); rg = g.pct_change()
        # a weekday missing in between that is a KNOWN NYSE holiday (a missing Yahoo row must not create a fake trade; review 17 Dec)
        from cfd_shadow import NYSE_HOL
        post = [d for p, d in zip(g.index[:-1], g.index[1:])
                if any(x.strftime("%Y-%m-%d") in NYSE_HOL for x in pd.bdate_range(p, d)[1:-1])]
        out["gld_posthol"] = (rg.loc[post] - 2 * COST) if post else pd.Series(dtype=float, index=pd.DatetimeIndex([]))
    if "TLT" in C and buyback_days is not None:
        rt = C["TLT"].dropna().pct_change()
        bd = [pd.Timestamp(d) for d in buyback_days if pd.Timestamp(d) in rt.index]
        out["tlt_buyback"] = (rt.loc[bd] - 2 * COST) if bd else pd.Series(dtype=float, index=pd.DatetimeIndex([]))
    return {k: v[v.index > pd.Timestamp(start)] for k, v in out.items()}


LONG_BUCKETS = ("10Y to 20Y", "20Y to 30Y", "10Y to 30Y", "7.5Y to 30Y")


def buyback_days(start=START):
    """Long-end buyback operation dates >= start from fiscaldata (scheduled ones included). None if unreachable."""
    try:
        import json, urllib.request
        u = ("https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/buybacks_operations"
             f"?filter=operation_date:gte:{start}&fields=operation_date,maturity_bucket&page%5Bsize%5D=500")
        d = json.load(urllib.request.urlopen(u, timeout=20))["data"]
        return sorted({x["operation_date"] for x in d if x.get("maturity_bucket") in LONG_BUCKETS})
    except Exception:
        return None


EXPECT = {"ung_thu": "2007-26 ~ +21..28 bp/trade after costs, hit ~54%, ~50 trades/yr",
          "reit_me": "2008-26 ~ +25 bp/month-end window (8.8-12 bp/day x 3) before costs",
          "tip_me": "2006-26 ~ +15..20 bp/window before costs",
          "fomc_safe": "2005-15 / 2016-26 ~ +13 / +27 bp per meeting after costs (t 1.0 / 2.5), 8 meetings/yr",
          "tlt_buyback": "2024-26 ~ +11 bp per operation day before costs vs -0.6 other days (t 1.3, 77 ops), ~25-30 ops/yr",
          "gld_posthol": "1995-2010 / 2011-26 ~ +51 / +18 bp per day before costs (t 2.3 / 1.7), ~9-10 days/yr"}


def report(px=None, start=START, bb="fetch"):
    """bb: list of buyback dates, None (no data) or 'fetch' (fiscaldata, only for live data: px is None)."""
    if bb == "fetch": bb = buyback_days(start) if px is None else None
    if px is None:
        import yfinance as yf
        px = yf.download(SYMS, start="2026-06-01", auto_adjust=True, progress=False)
    C = px["Close"] if isinstance(px.columns, pd.MultiIndex) else px
    T = trades(C, start, bb); lines = []
    for k in ("ung_thu", "reit_me", "tip_me", "fomc_safe", "gld_posthol", "tlt_buyback"):
        if k == "tlt_buyback" and bb is None: lines.append("- tlt_buyback: no buyback dates (fiscaldata unreachable)"); continue
        t = T.get(k, pd.Series(dtype=float))
        if len(t) == 0: lines.append(f"- {k}: no finished trade since {start} yet (research: {EXPECT[k]})"); continue
        lines.append(f"- {k}: {len(t)} trades, mean {t.mean()*1e4:+.1f} bp, total {((1 + t).prod() - 1)*100:+.2f}%, hit {(t > 0).mean()*100:.0f}% (research: {EXPECT[k]})")
    return "Watch-list shadow (EOD, no orders; rules frozen 12 Dec 2026):\n" + "\n".join(lines)


# 17 Dec 2026 (run H, research/mission/m3_cboe_tilt.md): WATCH - MRD entries when Cboe 1-month implied correlation (COR1M) is above
# its trailing 252d median earned more beyond the VIX effect (t +2.43 / +1.96), but a size tilt did not raise Sharpe. Forward record only.
def mrd_cor1m(mrd_w, R, cor, start=START):
    """mrd_w: MRD target weights decided at each close (QQQ/SMH/XLK); R: next-day returns aligned to the decision day;
    cor: COR1M closes. Returns (hi Series, lo Series) of MRD book next-day returns on entry days after start."""
    med = cor.rolling(252, min_periods=200).median()
    hi = (cor > med).where(med.notna()).reindex(mrd_w.index).ffill()
    act = (mrd_w.sum(axis=1) > 0) & hi.notna() & (mrd_w.index > pd.Timestamp(start))
    r = (mrd_w[act] * R[mrd_w.columns][act]).sum(axis=1)
    r = r[R[mrd_w.columns][act].notna().all(axis=1)]
    h = hi.reindex(r.index).astype(bool)
    return r[h], r[~h]


def mrd_cor1m_line(start=START):
    try:
        import io, requests, yfinance as yf
        import core_shadow as cs
        t = requests.get("https://cdn.cboe.com/api/global/us_indices/daily_prices/COR1M_History.csv", timeout=30).text
        d = pd.read_csv(io.StringIO(t)); d.columns = [c.upper() for c in d.columns]
        cor = pd.Series(pd.to_numeric(d["CLOSE"], errors="coerce").values, index=pd.to_datetime(d["DATE"])).sort_index().dropna()
        px = yf.download(cs.MRD, start="2025-06-01", auto_adjust=True, progress=False)
        C, H, L = px["Close"], px["High"], px["Low"]
        w = cs.weights(C.assign(TLT=C.QQQ, IAU=C.QQQ), H.assign(TLT=H.QQQ, IAU=H.QQQ), L.assign(TLT=L.QQQ, IAU=L.QQQ), start="2025-07-01")[cs.MRD]
        a, b = mrd_cor1m(w, C.pct_change().shift(-1), cor, start)
        f = lambda x: f"{len(x)} days, {x.mean()*1e4:+.1f} bp" if len(x) else "0 days"
        return f"- mrd_cor1m (MRD entry days by COR1M vs 1y median): high {f(a)} / low {f(b)} (research 2007-26: high +16..21 bp/day more beyond VIX; watch only)"
    except Exception as e:
        return f"- mrd_cor1m: no data ({e})"


# 17 Dec 2026 (run H, research/mission/m3_call_euphoria.md): WATCH - ETF-option put/call spike (z of 5d mean vs 252d > 1) -> QQQ next 20d
# higher in 2023-26 (t +3.2) but not in 2020-22. Forward record only; data = Cboe daily market statistics JSON (cache in the repo).
VOL_CACHE = "research/mission/cboe_daily_volumes.csv"


def etp_pc_signals(etp_pc, qqq, start=START, h=20):
    """etp_pc: daily ETP put/call ratio; qqq: closes. Returns DataFrame of signal days (z > 1) after start with fwd h-day QQQ return (NaN if open)."""
    s = etp_pc.reindex(qqq.index).ffill(limit=3)
    z = (s.rolling(5).mean() - s.rolling(252, min_periods=200).mean()) / s.rolling(252, min_periods=200).std()
    fwd = qqq.shift(-h) / qqq - 1
    d = pd.DataFrame({"z": z, "fwd": fwd})
    return d[(d.z > 1) & (d.index > pd.Timestamp(start))], z


def etp_pc_line(start=START, root=None):
    try:
        import os, requests, yfinance as yf
        root = root or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        p = os.path.join(root, VOL_CACHE)
        V = pd.read_csv(p, index_col=0, parse_dates=True)
        miss = [d for d in pd.bdate_range(V.index.max() + pd.Timedelta(days=1), pd.Timestamp.today().normalize())][:40]
        rows = []
        for d in miss:
            try:
                r = requests.get(f"https://cdn.cboe.com/data/us/options/market_statistics/daily/{d:%Y-%m-%d}_daily_options", timeout=15)
                if r.status_code != 200: continue
                j = r.json(); eq = {x["name"]: x for x in j.get("EQUITY OPTIONS", [])}.get("VOLUME")
                et = {x["name"]: x for x in j.get("EXCHANGE TRADED PRODUCTS", [])}.get("VOLUME")
                if eq and et: rows.append(dict(d=d, eq_call=eq["call"], eq_put=eq["put"], etp_call=et["call"], etp_put=et["put"]))
            except Exception:
                continue
        if rows:
            V = pd.concat([V, pd.DataFrame(rows).set_index("d")]).sort_index(); V = V[~V.index.duplicated()]; V.to_csv(p)
        V = V.astype(float)
        q = yf.download("QQQ", start=str((V.index.min()).date()), auto_adjust=True, progress=False)["Close"].squeeze()
        sig, z = etp_pc_signals(V.etp_put / V.etp_call, q, start)
        done = sig.fwd.dropna()
        res = f"{len(done)} finished, mean QQQ 20d {done.mean()*100:+.2f}%" if len(done) else "none finished"
        return f"- etp_pc (ETF-option put/call z > 1 -> QQQ next 20d): today z {z.dropna().iloc[-1]:+.2f}; {len(sig)} signal days since {start} ({res}); research 2023-26 +10.3% vs +1.7%, 2020-22 none; watch only"
    except Exception as e:
        return f"- etp_pc: no data ({e})"


if __name__ == "__main__":
    print(report(start=sys.argv[1] if len(sys.argv) > 1 else START))
