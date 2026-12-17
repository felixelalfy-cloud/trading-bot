"""13 Dec 2026 (mission M7): SHADOW forward test of the IBKR 'CFD engine' candidate (research/mission/m7_cfd_engine*.md).
No orders, no keys. Rules frozen 13 Dec 2026, account 3,000 USD, all legs as IBKR US-ETF CFDs filled at the close (MOC):
  MRD-QQQ: long 1x account when QQQ IBS < 0.3 or (RSI2 < 20 and close > SMA200), decided at the close, held while on.
  tme: long 1x TLT over the last 3 trading days of each month.  auct: short 1x TLT over return days -4..0 of each 30y auction.
Costs: USD 1 per order (min fee) / 3,000 + 1 bp half-spread per side; financing Fed funds (FRED DFF) +2.5% long, -2.5% short (retail)
(per calendar night; falls back to 4% when FRED is unreachable). Backtest yardstick: Sharpe 0.81 / 1.24 (2006-15 / 2016-26)."""
import io, json, os, urllib.request, numpy as np, pandas as pd
START = "2026-12-14"; ACCT = 3000.0
NYSE_HOL = {"2026-01-01", "2026-01-19", "2026-02-16", "2026-04-03", "2026-05-25", "2026-06-19", "2026-07-03", "2026-09-07",
            "2026-11-26", "2026-12-25", "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18",
            "2027-07-05", "2027-09-06", "2027-11-25", "2027-12-24",
            "2028-01-17", "2028-02-21", "2028-04-14", "2028-05-29", "2028-06-19", "2028-07-04", "2028-09-04", "2028-11-23", "2028-12-25"}   # 2028 added 17 Dec 2026 (ICE release)
FIN = 0.025   # IBKR share CFD financing BM +/- 1.5% plus 1% for MiFID retail clients (ibkr-share-cfds page, 13 Dec 2026)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rsi2(c):
    d = c.diff(); up = d.clip(lower=0).ewm(alpha=0.5).mean(); dn = (-d.clip(upper=0)).ewm(alpha=0.5).mean()
    return 100 - 100 / (1 + up / dn)


def ac_scale(c, n=252):
    """17 Dec 2026 (run M, m1_mrd_acscale.md): real-money MRD insurance - x1 if QQQ lag-1 autocorr over n days < 0, x0.5 if 0..+0.10,
    x0 above (known at the close, used next day). 1 while there is not enough history."""
    r = c.pct_change(); ac = r.rolling(n).corr(r.shift(1))
    return pd.Series(np.where(ac < 0, 1.0, np.where(ac <= 0.10, 0.5, 0.0)), index=c.index).where(ac.notna(), 1.0)


def legs(C, H, L, auctions, ff=None, acct=ACCT, insured=False):
    """C/H/L: DataFrames with QQQ and TLT. auctions: list of dates. ff: Fed funds in decimals (Series) or None.
    -> DataFrame of daily returns per leg (mrd, tme, auct) on the account, decisions at each close."""
    idx = C.index; R = C[["QQQ", "TLT"]].pct_change().fillna(0)
    ff = (ff.reindex(idx, method="ffill").fillna(0.04) if ff is not None else pd.Series(0.04, index=idx))
    nights = pd.Series(idx, index=idx).diff().dt.days.fillna(1)
    fl = (ff + FIN) / 360 * nights; fs = -(ff - FIN) / 360 * nights
    c = C["QQQ"]; ibs = (c - L["QQQ"]) / (H["QQQ"] - L["QQQ"]).replace(0, np.nan)
    m = ((ibs < 0.3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float)
    if insured: m = m * ac_scale(c)
    m = m.shift(1).fillna(0)
    pos = pd.Series(idx, index=idx).groupby([idx.year, idx.month]).transform(lambda g: np.arange(len(g))[::-1])
    # 13 Dec 2026: in the month still running, add the trading days left after the last bar (else the last 3 bars of a
    # running month always looked like the month-end window and the nightly shadow booked tme P&L mid-month)
    if len(idx):
        last = idx[-1]; me = last + pd.offsets.MonthEnd(0)
        left = [d for d in pd.bdate_range(last + pd.Timedelta(days=1), me) if d.strftime("%Y-%m-%d") not in NYSE_HOL]
        cur = (idx.year == last.year) & (idx.month == last.month)
        pos[cur] = pos[cur] + len(left)
    tme = (pos < 3).astype(float)
    au = pd.Series(0.0, index=idx)
    for a in pd.to_datetime(list(auctions)):
        i = idx.searchsorted(a)
        if i < len(idx) and idx[i] == a: au.iloc[max(0, i - 4):i + 1] = 1.0
    cs = 1.0 / acct + 0.0001
    out = pd.DataFrame({"mrd": m * (R["QQQ"] - fl) - m.diff().abs().fillna(0) * cs,
                        "tme": tme * (R["TLT"] - fl) - tme.diff().abs().fillna(0) * cs,
                        "auct": au * (-R["TLT"] - fs) - au.diff().abs().fillna(0) * cs}, index=idx)
    return out


def report(px=None, start=START, ff=None):
    if px is None:
        import yfdl   # 17 Dec 2026: retries if yfinance drops a symbol
        px = yfdl.full(["QQQ", "TLT"], start="2025-06-01")
    if ff is None:
        try:
            raw = urllib.request.urlopen("https://fred.stlouisfed.org/graph/fredgraph.csv?id=DFF", timeout=20).read().decode()
            ff = pd.to_numeric(pd.read_csv(io.StringIO(raw), index_col=0, parse_dates=True).iloc[:, 0], errors="coerce") / 100
        except Exception:
            ff = None
    dates = json.load(open(os.path.join(ROOT, "research/brute/auctions_30y.json")))["dates"]
    L_ = legs(px["Close"], px["High"], px["Low"], dates, ff)
    L_ = L_[L_.index > pd.Timestamp(start)]
    if len(L_) == 0: return f"CFD engine shadow (3,000 USD, M7 candidate): starts {start} (no data yet)."
    tot = L_.sum(axis=1); eq = (1 + tot).cumprod()
    q = px["Close"]["QQQ"].pct_change().reindex(L_.index).fillna(0); qe = (1 + q).cumprod()
    per = {k: f"{((1 + v).prod() - 1) * 100:+.2f}%" for k, v in L_.items()}
    # 13 Dec 2026 (research/mission/m3_auct_1979.md): a real-money start would use MRD + tme only (auct unproven before 2003)
    core = L_[[c for c in ("mrd", "tme") if c in L_]].sum(axis=1); ce = (1 + core).cumprod()
    Li = legs(px["Close"], px["High"], px["Low"], dates, ff, insured=True); Li = Li[Li.index > pd.Timestamp(start)]
    ins = f"{((1 + Li['mrd']).prod() - 1) * 100:+.2f}% (scale now x{ac_scale(px['Close']['QQQ']).iloc[-1]:.1f})"
    return (f"CFD engine shadow (3,000 USD, M7 candidate, EOD, no orders): {len(L_)} days since {start}: "
            f"{(eq.iloc[-1] - 1) * 100:+.2f}% (= {ACCT * (eq.iloc[-1] - 1):+.0f} USD), max DD {((eq / eq.cummax()) - 1).min() * 100:.1f}%, "
            f"QQQ {(qe.iloc[-1] - 1) * 100:+.2f}%; legs {per}; MRD+tme only {(ce.iloc[-1] - 1) * 100:+.2f}% (max DD {((ce / ce.cummax()) - 1).min() * 100:.1f}%); MRD autocorr-insured {ins}. Yardstick: backtest Sharpe 0.77/1.20 (retail financing), ~+13-22%/yr, DD ~-17%.")


if __name__ == "__main__":
    print(report())
