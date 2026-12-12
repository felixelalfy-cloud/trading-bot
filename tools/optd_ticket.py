"""12 Dec 2026 (mission M5/M7): IBKR option D ORDER TICKET preview for Felix's real account. Prints orders only; places NOTHING.
Signal = tools/optd_shadow.py weights (frozen rule, US proxies QQQ/TLT/GLD/SHY). Orders are in the UCITS twins on Xetra:
  QQQ -> LYMS (Nasdaq-100, Amundi), TLT -> SXRC (20+yr US Treasury; priced with IS04.DE, same index; confirm symbol in IBKR),
  GLD -> 4GLD (Xetra-Gold), SHY -> XEON (EUR money market).
Whole shares only, 10-point band per leg (no order if the leg's weight moves <= 10 pts), limit = last close +/- 0.3%.
Fee estimate 1.40 EUR per order (IBKR fixed, ~1,000 EUR account). Felix checks the fee preview and places orders himself.
Usage: python tools/optd_ticket.py [--eur 1000] [--held LYMS=2,XEON=5 --cash 40] [--preview]
  --preview: use today's signal as if today were month-end (to see what is coming); default = last finished month-end."""
import sys, argparse, os
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import optd_shadow as o

MAP = {"QQQ": ("LYMS", "LYMS.DE"), "TLT": ("SXRC", "IS04.DE"), "GLD": ("4GLD", "4GLD.DE"), "SHY": ("XEON", "XEON.DE")}
FEE = 1.40; BAND = 0.10; LIMIT = 0.003


def target_weights(px, preview=False):
    """Weights at the last finished month-end close, or (preview) at the last close as if it were month-end.
    optd_shadow.weights decides at the last available close of every month, so the current month's row = today's signal."""
    T = o.weights(px)
    if preview: return T.iloc[-1], T.index[-1]
    done = T[T.index.to_period("M") < px.index[-1].to_period("M")]
    return done.iloc[-1], done.index[-1]


def ticket(w, eur_px, eur=1000.0, held=None, cash=None):
    """w: target weights by proxy; eur_px: last EUR price by UCITS symbol; held: {UCITS: shares}; cash: free EUR cash
    (default: eur if nothing is held, else 0). Returns (table, text)."""
    held = held or {}
    val = {MAP[k][0]: held.get(MAP[k][0], 0) * eur_px[MAP[k][0]] for k in MAP}
    if cash is None: cash = eur if not held else 0.0
    total = sum(val.values()) + cash
    rows = []
    for k, (sym, _) in MAP.items():
        p = eur_px[sym]; cur_w = val[sym] / total if total else 0.0; tw = float(w.get(k, 0.0))
        tgt_sh = int(np.floor(tw * (total - len(MAP) * FEE) / p)) if p > 0 else 0   # keep room for fees
        d = tgt_sh - held.get(sym, 0)
        trade = abs(tw - cur_w) > BAND or (not held and tgt_sh > 0)
        if sym == "XEON" and any(r["order"] != "-" for r in rows): trade = True   # money market absorbs the other legs' trades
        rows.append(dict(sym=sym, target_w=round(tw, 3), now_w=round(cur_w, 3), price_eur=round(p, 3), target_sh=tgt_sh,
                         now_sh=held.get(sym, 0), order=(("BUY" if d > 0 else "SELL") + f" {abs(d)}") if trade and d != 0 else "-",
                         limit=round(p * (1 + LIMIT if d > 0 else 1 - LIMIT), 2) if trade and d != 0 else None))
    t = pd.DataFrame(rows)
    n = int((t.order != "-").sum())
    spend = sum((r["target_sh"] if r["order"] != "-" else r["now_sh"]) * r["price_eur"] for r in rows)
    txt = (t.to_markdown(index=False) + f"\n\nOrders: {n} -> fees ~{n * FEE:.2f} EUR ({n * FEE / total * 100:.2f}% of {total:,.0f} EUR). "
           f"Invested after orders ~{spend:,.0f} EUR, left in cash ~{total - spend:,.0f} EUR (whole shares). "
           "Sell orders first, then buys. Limit orders, Xetra, DAY. Check IBKR's fee preview; nothing is placed by Claude.")
    return t, txt


def main(argv=None):
    a = argparse.ArgumentParser(); a.add_argument("--eur", type=float, default=1000.0); a.add_argument("--held", default=""); a.add_argument("--cash", type=float, default=None)
    a.add_argument("--preview", action="store_true"); x = a.parse_args(argv)
    held = {k: int(v) for k, v in (s.split("=") for s in x.held.split(",") if s)} if x.held else {}
    print(report(x.eur, held, x.cash, x.preview))


def report(eur=1000.0, held=None, cash=None, preview=True):
    """Ticket text with live yfinance prices (used by tools/bf_scorecard.py as a nightly preview)."""
    import yfinance as yf
    px = yf.download(list(MAP), start="2025-01-01", auto_adjust=True, progress=False)["Close"].dropna()
    ep = yf.download([v[1] for v in MAP.values()], period="10d", auto_adjust=True, progress=False)["Close"].ffill().iloc[-1]
    eur_px = {MAP[k][0]: float(ep[MAP[k][1]]) for k in MAP}
    w, d = target_weights(px, preview)
    t, txt = ticket(w, eur_px, eur, held or {}, cash)
    return f"IBKR option D ticket ({'PREVIEW, signal at ' if preview else 'month-end signal of '}{d:%Y-%m-%d}; prices = last close)\n\n" + txt


if __name__ == "__main__":
    main()
