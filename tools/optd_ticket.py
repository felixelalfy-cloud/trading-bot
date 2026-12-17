"""12 Dec 2026 (mission M5/M7): IBKR option D ORDER TICKET preview for Felix's real account. Prints orders only; places NOTHING.
Signal = tools/optd_shadow.py weights (frozen rule, US proxies QQQ/TLT/GLD/SHY). Orders are in the UCITS twins on Xetra:
  QQQ -> LYMS (Nasdaq-100, Amundi), TLT -> IS04 (iShares $ Treasury Bond 20+yr UCITS, USD Dist, Xetra; 17 Dec 2026: was SXRC priced with IS04.DE, but SXRC is a
  different share class at ~4.2 EUR vs IS04 ~2.9 EUR -> wrong share count/limit; now IS04 in both maps),
  GLD -> 4GLD (Xetra-Gold), SHY -> XEON (EUR money market).
Whole shares only, 10-point band per leg (no order if the leg's weight moves <= 10 pts), limit = last close +/- 0.3%.
Fee estimate 1.40 EUR per order (IBKR fixed, ~1,000 EUR account). Felix checks the fee preview and places orders himself.
Usage: python tools/optd_ticket.py [--eur 1000] [--held LYMS=2,XEON=5 --cash 40] [--preview] [--fractional]
  --preview: use today's signal as if today were month-end (to see what is coming); default = last finished month-end."""
import sys, argparse, os
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import optd_shadow as o

MAP = {"QQQ": ("LYMS", "LYMS.DE"), "TLT": ("IS04", "IS04.DE"), "GLD": ("4GLD", "4GLD.DE"), "SHY": ("XEON", "XEON.DE")}
# 13 Dec 2026 (run G): IBKR fractional list (ibkr.com/download/fracshare_stk.csv, fetched 13 Dec): XNAS (Xetra IBIS2), IS04
# (Xetra IBIS2), 4GLD (Xetra), XEON (Xetra) are fraction-eligible; LYMS is NOT, SXRC only on gettex. With ~1,000 EUR, whole
# shares leave the Nasdaq leg far off target (e.g. 1 LYMS = 10% instead of 18%) -> --fractional uses this map.
MAP_FRAC = {"QQQ": ("XNAS", "XNAS.DE"), "TLT": ("IS04", "IS04.DE"), "GLD": ("4GLD", "4GLD.DE"), "SHY": ("XEON", "XEON.DE")}
FEE = 1.40; BAND = 0.10; LIMIT = 0.003; MIN_ADD = 150.0
# 17 Dec 2026 (run M): Xetra trading holidays (Deutsche Boerse calendar: New Year, Good Friday, Easter Monday, 1 May, 24-26 Dec,
# 31 Dec). The month-end signal is known after the US close (22:00 Berlin), so orders go in on the NEXT Xetra trading day.
XETRA_HOL = {pd.Timestamp(d) for d in (
    "2026-01-01", "2026-04-03", "2026-04-06", "2026-05-01", "2026-12-24", "2026-12-25", "2026-12-31",
    "2027-01-01", "2027-03-26", "2027-03-29", "2027-12-24", "2027-12-31",
    "2028-04-14", "2028-04-17", "2028-05-01", "2028-12-25", "2028-12-26", "2029-01-01")}


def _xdays(a, b):
    """Xetra trading days after a up to and including b."""
    return sum(1 for d in pd.date_range(a + pd.Timedelta(days=1), b) if d.weekday() < 5 and d not in XETRA_HOL)


def stale_warning(raw, now=None, days=2):
    """17 Dec 2026 (run M): Yahoo EUR prices are forward-filled; warn when a twin's last real price is more than `days` XETRA TRADING
    days old (weekends and XETRA_HOL do not count) so Felix does not size orders off a stale quote."""
    now = pd.Timestamp(now or pd.Timestamp.now().normalize())
    old = {c: raw[c].last_valid_index() for c in raw.columns}
    bad = [f"{c} last {d:%d %b}" if d is not None else f"{c} no price" for c, d in old.items() if d is None or _xdays(pd.Timestamp(d).tz_localize(None).normalize(), now) > days]
    return ("WARNING stale EUR price: " + ", ".join(bad) + " - check the live quote in IBKR before ordering.\n\n") if bad else ""


def month_end_day(today):
    """Last NYSE trading day of `today`'s month (cfd_shadow.NYSE_HOL, 2026-28) = the option D decision day."""
    from cfd_shadow import NYSE_HOL
    d = (pd.Timestamp(today).normalize() + pd.offsets.MonthEnd(0))
    while d.weekday() >= 5 or d.strftime("%Y-%m-%d") in NYSE_HOL: d -= pd.Timedelta(days=1)
    return d


def next_xetra_day(after):
    """First Xetra trading day strictly after `after` (weekends + XETRA_HOL skipped). Extend XETRA_HOL for 2029 in 2028."""
    d = pd.Timestamp(after).normalize() + pd.Timedelta(days=1)
    while d.weekday() >= 5 or d in XETRA_HOL: d += pd.Timedelta(days=1)
    return d


def target_weights(px, preview=False):
    """Weights at the last finished month-end close, or (preview) at the last close as if it were month-end.
    optd_shadow.weights decides at the last available close of every month, so the current month's row = today's signal."""
    T = o.weights(px)
    if preview: return T.iloc[-1], T.index[-1]
    done = T[T.index.to_period("M") < px.index[-1].to_period("M")]
    return done.iloc[-1], done.index[-1]


def ticket(w, eur_px, eur=1000.0, held=None, cash=None, frac=False, mp=None):
    """w: target weights by proxy; eur_px: last EUR price by UCITS symbol; held: {UCITS: shares}; cash: free EUR cash
    (default: eur if nothing is held, else 0). frac: fractional shares (3 decimals, IBKR), mp: symbol map. Returns (table, text)."""
    MAP = mp or (MAP_FRAC if frac else globals()["MAP"])
    held = held or {}
    val = {MAP[k][0]: held.get(MAP[k][0], 0) * eur_px[MAP[k][0]] for k in MAP}
    if cash is None: cash = eur if not held else 0.0
    total = sum(val.values()) + cash
    rows = []
    for k, (sym, _) in MAP.items():
        p = eur_px[sym]; cur_w = val[sym] / total if total else 0.0; tw = float(w.get(k, 0.0))
        raw = tw * (total - len(MAP) * FEE) / p if p > 0 else 0.0                    # keep room for fees
        tgt_sh = float(np.floor(raw * 1000) / 1000) if frac else int(np.floor(raw))
        d = tgt_sh - held.get(sym, 0)
        trade = abs(tw - cur_w) > BAND or (not held and tgt_sh > 0)
        if sym == "XEON" and any(r["order"] != "-" for r in rows): trade = True   # money market absorbs the other legs' trades
        rows.append(dict(sym=sym, target_w=round(tw, 3), now_w=round(cur_w, 3), price_eur=round(p, 3), target_sh=tgt_sh,
                         now_sh=held.get(sym, 0), order=(("BUY" if d > 0 else "SELL") + f" {round(abs(d), 3):g}") if trade and abs(d) > 1e-9 else "-",
                         limit=round(p * (1 + LIMIT if d > 0 else 1 - LIMIT), 2) if trade and abs(d) > 1e-9 else None))
    # 17 Dec 2026 (run M): new money (cash >= MIN_ADD) with no band breach would sit idle -> ONE buy order into the most
    # under-weight leg (fee 1.40 EUR = <1% of 150 EUR). Uses only the free cash, keeps the fee reserve.
    if held and cash >= MIN_ADD and all(r["order"] == "-" for r in rows):
        gap = {r["sym"]: r["target_w"] * total - r["now_sh"] * r["price_eur"] for r in rows if r["price_eur"] > 0}
        sym = max(gap, key=gap.get) if gap else None
        if sym and gap[sym] > 0:
            r = next(r for r in rows if r["sym"] == sym); lim = round(r["price_eur"] * (1 + LIMIT), 2)
            eur_ = min(gap[sym], cash - FEE)                 # review fix: never past the leg's target, never more than the cash
            buy = eur_ / lim; buy = float(np.floor(buy * 1000) / 1000) if frac else int(np.floor(buy))   # sized at the LIMIT price
            if buy > 0:
                r.update(target_sh=r["now_sh"] + buy, order=f"BUY {buy:g}", limit=lim)
    t = pd.DataFrame(rows)
    t["limit"] = t["limit"].astype(object).where(t["limit"].notna(), "")   # 17 Dec 2026: blank instead of 'nan' when no order
    n = int((t.order != "-").sum())
    spend = sum((r["target_sh"] if r["order"] != "-" else r["now_sh"]) * r["price_eur"] for r in rows)
    txt = (t.to_markdown(index=False) + f"\n\nOrders: {n} -> fees ~{n * FEE:.2f} EUR ({n * FEE / total * 100:.2f}% of {total:,.0f} EUR). "
           f"Invested after orders ~{spend:,.0f} EUR, left in cash ~{total - spend:,.0f} EUR ({'fractional shares, IBKR' if frac else 'whole shares'}). "
           "Sell orders first, then buys. Limit orders, Xetra, DAY. Check IBKR's fee preview; nothing is placed by Claude.")
    return t, txt


def main(argv=None):
    a = argparse.ArgumentParser(); a.add_argument("--eur", type=float, default=1000.0); a.add_argument("--held", default=""); a.add_argument("--cash", type=float, default=None)
    a.add_argument("--preview", action="store_true"); a.add_argument("--fractional", action="store_true"); x = a.parse_args(argv)
    held = {k: float(v) for k, v in (s.split("=") for s in x.held.split(",") if s)} if x.held else {}
    print(report(x.eur, held, x.cash, x.preview, x.fractional))


def report(eur=1000.0, held=None, cash=None, preview=True, frac=False):
    """Ticket text with live yfinance prices (used by tools/bf_scorecard.py as a nightly preview)."""
    MAP = MAP_FRAC if frac else globals()["MAP"]
    px = o.download(list(MAP), start="2025-01-01").dropna()
    raw = o.download([v[1] for v in MAP.values()], period="10d")
    ep = raw.ffill().iloc[-1]
    warn = stale_warning(raw)
    eur_px = {MAP[k][0]: float(ep[MAP[k][1]]) for k in MAP}
    w, d = target_weights(px, preview)
    t, txt = ticket(w, eur_px, eur, held or {}, cash, frac=frac, mp=MAP)
    me = month_end_day(px.index[-1])
    when = (f"coming decision {me:%a %d %b} US close -> place on Xetra {next_xetra_day(me):%a %d %b %Y}" if preview else
            f"place on Xetra {next_xetra_day(d):%a %d %b %Y} (first Xetra trading day after the signal)")
    return warn + (f"IBKR option D ticket ({'PREVIEW, signal at ' if preview else 'month-end signal of '}{d:%Y-%m-%d}; prices = last close; {when})\n\n" + txt)


if __name__ == "__main__":
    main()
