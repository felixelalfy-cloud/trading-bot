"""12 Dec 2026 (mission M3/M4): forward SHADOW of WATCH-list rules (research that came close but failed the pass rule).
No orders, no keys, end-of-day data only. Each rule is frozen here so that 2027 data is a true out-of-sample check.
  ung_thu : SHORT UNG from Wednesday close to Thursday close (gas storage report day; research/mission/m3_ung_thursday.md)
  reit_me : LONG 50/50 VNQ + PFF over the last 3 trading days of each month (research/mission/m3_monthend_proxies.md)
  tip_me  : LONG TIP over the last 3 trading days of each month (nearest-miss add-on, research/mission/m3_tme_tip_mbb.md)
  fomc_safe: LONG 50/50 GLD + TLT from the close 2 days before an FOMC decision day to that day's close (added 13 Dec 2026,
             research/mission/m3_fomc_gold.md; dates = Fed calendar, federalreserve.gov/monetarypolicy/fomccalendars.htm)
Cost 0.03% per side. Output: one line per rule (trades, mean bp per trade, total %), used by tools/bf_scorecard.py."""
import sys, numpy as np, pandas as pd

START = "2026-12-14"
COST = 0.0003
SYMS = ["UNG", "VNQ", "PFF", "TIP", "GLD", "TLT"]
# FOMC statement days (2nd meeting day), official 2027 calendar fetched 13 Dec 2026. Refresh when the 2028 calendar is out.
FOMC = ["2027-01-27", "2027-03-17", "2027-04-28", "2027-06-09", "2027-07-28", "2027-09-15", "2027-10-27", "2027-11-17"]


def last_n_mask(idx, n=3):
    ym = idx.to_period("M")
    rank = pd.Series(1, index=idx).groupby(ym).cumsum(); cnt = pd.Series(1, index=idx).groupby(ym).transform("sum")
    return ((cnt - rank) < n).values


def trades(C, start=START):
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
    return {k: v[v.index > pd.Timestamp(start)] for k, v in out.items()}


EXPECT = {"ung_thu": "2007-26 ~ +21..28 bp/trade after costs, hit ~54%, ~50 trades/yr",
          "reit_me": "2008-26 ~ +25 bp/month-end window (8.8-12 bp/day x 3) before costs",
          "tip_me": "2006-26 ~ +15..20 bp/window before costs",
          "fomc_safe": "2005-15 / 2016-26 ~ +13 / +27 bp per meeting after costs (t 1.0 / 2.5), 8 meetings/yr"}


def report(px=None, start=START):
    if px is None:
        import yfinance as yf
        px = yf.download(SYMS, start="2026-06-01", auto_adjust=True, progress=False)
    C = px["Close"] if isinstance(px.columns, pd.MultiIndex) else px
    T = trades(C, start); lines = []
    for k in ("ung_thu", "reit_me", "tip_me", "fomc_safe"):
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


if __name__ == "__main__":
    print(report(start=sys.argv[1] if len(sys.argv) > 1 else START))
