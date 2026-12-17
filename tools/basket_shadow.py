"""12 Dec 2026 pm (mission M7): SHADOW of the possible real-money MRD route (research/mission/m7_mrd_basket.md): QQQ MRD signal
(IBS < 0.3 or RSI2 < 20 above SMA200, at the close) executed in an equal-weight basket of AAPL/MSFT/AMZN/GOOGL (US stocks,
no ETF/KID problem), held to the next close while the signal is on. Cost 0.05%/side (IBKR tiered from ~5k USD). No orders."""
import sys, numpy as np, pandas as pd
START = "2026-12-14"; BASKET = ["AAPL", "MSFT", "AMZN", "GOOGL"]; COST = 0.0005


def rsi2(c):
    d = c.diff(); up = d.clip(lower=0).ewm(alpha=0.5).mean(); dn = (-d.clip(upper=0)).ewm(alpha=0.5).mean()
    return 100 - 100 / (1 + up / dn)


def run(C, H, L, start=START):
    q = C["QQQ"]; ibs = (q - L["QQQ"]) / (H["QQQ"] - L["QQQ"]).replace(0, np.nan)
    sig = ((ibs < 0.3) | ((rsi2(q) < 20) & (q > q.rolling(200).mean()))).astype(float)
    sig[sig.index < pd.Timestamp(start)] = 0.0
    pos = sig.shift(1).fillna(0); br = C[BASKET].pct_change().mean(axis=1).fillna(0)
    r = pos * br - pos.diff().abs().fillna(0) * COST
    return r[r.index > pd.Timestamp(start)], sig


def report(px=None, start=START):
    if px is None:
        import yfdl   # 17 Dec 2026: retries if yfinance drops a symbol
        px = yfdl.full(BASKET + ["QQQ"], start="2025-06-01")
    r, sig = run(px["Close"], px["High"], px["Low"], start)
    if len(r) == 0: return f"IBKR basket shadow (QQQ dip signal -> AAPL/MSFT/AMZN/GOOGL, 0.05%/side): starts {start} (no data yet)."
    eq = (1 + r).cumprod(); n = int((sig.diff() > 0).loc[start:].sum())
    return (f"IBKR basket shadow since {start} ({len(r)} days): {(eq.iloc[-1]-1)*100:+.2f}% , max DD {((eq/eq.cummax())-1).min()*100:.1f}%, "
            f"{n} entries. Holding after last close: {'basket' if sig.iloc[-1] else 'cash'}.")


if __name__ == "__main__":
    print(report(start=sys.argv[1] if len(sys.argv) > 1 else START))
