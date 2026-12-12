"""12 Dec 2026 (mission M7): ORDER TICKET for the basket-MRD real-money route (research/mission/m7_mrd_basket*.md).
Prints what Felix WOULD enter at IBKR shortly before 15:50 NY (21:50 Berlin) as MOC orders. Places NO orders, needs no keys.
Rule: QQQ IBS < 0.3 (price now vs today's high/low) or (RSI2 < 20 and QQQ > SMA200) -> hold the basket (equal weight) to the
next close; otherwise flat. Only sensible from ~5k USD (IBKR tiered 0.35 USD min/order -> ~0.05%/side).
Usage: python tools/basket_ticket.py ACCOUNT_USD [held: yes/no]"""
import sys, numpy as np, pandas as pd
BASKET = ["AAPL", "MSFT", "AMZN", "GOOGL"]


def rsi2_last(closes):
    c = pd.Series(closes, dtype=float); d = c.diff(); up = d.clip(lower=0).ewm(alpha=0.5).mean(); dn = (-d.clip(upper=0)).ewm(alpha=0.5).mean()
    return float(100 - 100 / (1 + up.iloc[-1] / dn.iloc[-1])) if dn.iloc[-1] > 0 else 100.0


def decide(q_hist, q_hi, q_lo, q_now):
    """q_hist: QQQ daily closes BEFORE today; q_hi/q_lo: today's range so far; q_now: price now. -> (signal, why)"""
    ibs = (q_now - q_lo) / (q_hi - q_lo) if q_hi > q_lo else 0.5
    closes = list(q_hist) + [q_now]; rsi = rsi2_last(closes); sma = float(np.mean(closes[-200:]))
    sig = ibs < 0.3 or (rsi < 20 and q_now > sma)
    return sig, f"QQQ IBS {ibs:.2f}, RSI2 {rsi:.0f}, {'above' if q_now > sma else 'below'} SMA200 {sma:.2f}"


def ticket(account_usd, prices, signal, held, min_fee=0.35):
    """prices: {sym: last}. Returns list of order lines. held: basket currently held (from yesterday)."""
    lines = []
    if signal and not held:
        per = account_usd / len(BASKET)
        for s in BASKET:
            q = int(per // prices[s])
            if q >= 1: lines.append(f"BUY  {q:>4} {s:<5} MOC (~{q*prices[s]:,.0f} USD, fee ~{max(min_fee, 0.0035*q):.2f} USD)")
    elif not signal and held:
        lines = [f"SELL ALL {s} MOC" for s in BASKET]
    else:
        lines = ["no order (" + ("keep holding" if held else "stay flat") + ")"]
    return lines


def main():
    acct = float(sys.argv[1]) if len(sys.argv) > 1 else 5000.0
    held = len(sys.argv) > 2 and sys.argv[2].lower().startswith("y")
    import yfinance as yf
    d = yf.download(["QQQ"] + BASKET, period="400d", auto_adjust=False, progress=False)
    q = d["Close"]["QQQ"].dropna(); today = q.index[-1]
    sig, why = decide(q.iloc[:-1].values, float(d["High"]["QQQ"].iloc[-1]), float(d["Low"]["QQQ"].iloc[-1]), float(q.iloc[-1]))
    prices = {s: float(d["Close"][s].dropna().iloc[-1]) for s in BASKET}
    print(f"Basket-MRD ticket for {today:%Y-%m-%d} (data = last available bar; run at ~15:45 NY for a live view)")
    print(f"Signal: {'ON' if sig else 'off'} - {why}. Account {acct:,.0f} USD, held now: {held}")
    if acct < 4000: print("WARNING: below ~5k USD the fees (~0.35 USD/order) eat the edge (research/mission/m7_mrd_basket_small.md).")
    for l in ticket(acct, prices, sig, held): print("  " + l)
    print("Felix places orders himself. Paper/forward check: logs/bf_scorecard.md (IBKR basket shadow).")


if __name__ == "__main__":
    main()
