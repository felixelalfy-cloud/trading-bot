"""MRD watch levels (12 Dec 2026, mission worker). Read-only, no keys.
For each MRD symbol: the highest close at which RSI2 (same formula as bf_live.mr_state) would be < 20 on the next session,
and the SMA200 it must stay above. The IBS path (IBS < 0.3) fires whenever the 15:50 price sits in the bottom 30% of the day's range.
Usage: python tools/mrd_levels.py [out.md]"""
import sys, numpy as np, pandas as pd

def rsi2_last(closes):
    cl = pd.Series(np.asarray(closes, float)); d = cl.diff()
    up = d.clip(lower=0).ewm(alpha=0.5).mean(); dn = (-d.clip(upper=0)).ewm(alpha=0.5).mean()
    return float(100 - 100 / (1 + up.iloc[-1] / dn.iloc[-1])) if dn.iloc[-1] > 0 else 100.0

def rsi_trigger(hist, thr=20.0, lo=0.5, hi=1.5, it=60):
    """highest next close c (as a price) with RSI2(hist + [c]) < thr; None if even a 50% drop does not get there."""
    last = float(hist[-1]); a, b = last * lo, last * hi
    if rsi2_last(list(hist) + [a]) >= thr: return None
    if rsi2_last(list(hist) + [b]) < thr: return b
    for _ in range(it):
        m = (a + b) / 2
        if rsi2_last(list(hist) + [m]) < thr: a = m
        else: b = m
    return a

def levels(hist, thr=20.0):
    hist = list(map(float, hist)); last = hist[-1]; trig = rsi_trigger(hist, thr)
    sma = float(np.mean(hist[-199:] + [trig if trig else last]))
    return dict(last=last, rsi_now=rsi2_last(hist), trigger=trig, trig_pct=(trig / last - 1) * 100 if trig else None,
                sma200=sma, rsi_path_live=bool(trig and trig > sma))

def report():
    import yfinance as yf
    rows = []
    for s in ["QQQ", "SMH", "XLK"]:
        c = yf.download(s, period="2y", auto_adjust=False, progress=False)["Close"].squeeze().dropna()
        L = levels(c.values)
        rows.append(f"| {s} | {c.index[-1].date()} | {L['last']:.2f} | {L['rsi_now']:.0f} | "
                    f"{L['trigger']:.2f} ({L['trig_pct']:+.1f}%) | {L['sma200']:.2f} | {'yes' if L['rsi_path_live'] else 'no (below SMA200: only the IBS path can buy)'} |")
    md = ["# MRD watch levels (next session)", "",
          "| sym | data to | last close | RSI2 now | RSI2<20 if 15:50 price below | SMA200 | RSI path possible |", "|---|---|---|---|---|---|---|", *rows, "",
          "IBS path: buy also whenever the 15:50 price is in the bottom 30% of the day's high-low range (any trend)."]
    return "\n".join(md)

def main(out=None):
    txt = report(); print(txt)
    if out: open(out, "w").write(txt + "\n")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
