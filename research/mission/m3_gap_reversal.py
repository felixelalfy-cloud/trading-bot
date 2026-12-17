"""17 Dec 2026 (run K): opening-gap reversal on liquid ETFs, daily OHLC only (no intraday data needed).
Rule fixed in advance: if today's open is below yesterday's close by more than G (gap down), buy at the open, sell at the close
(open->close). Mirror: gap up > G -> short open->close. G in {0.5, 1.0, 1.5}% and z-scaled (gap / 20d sd of close-close > 1).
Cost 0.03%/side (Alpaca ETF) + 0.02%/side open-auction slippage = 0.10% round trip. Periods 2000-12 / 2013-26 (split fixed).
Pass = Sharpe >= 0.8 and t >= 2 in BOTH halves (as a stand-alone daily sleeve, returns on trade days, 0 otherwise)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import numpy as np, pandas as pd, yfdl

SYMS = ["QQQ", "SPY", "SMH", "XLK", "IWM"]
COST = 0.0010
d = yfdl.full(SYMS, start="1999-01-01", auto_adjust=True)
O, C = d["Open"], d["Close"]
rows = []
def stats(r):
    r = r.dropna()
    if len(r) < 50: return dict(n=0)
    tr = r[r != 0]
    sh = r.mean() / r.std() * np.sqrt(252) if r.std() > 0 else 0
    t = tr.mean() / tr.std() * np.sqrt(len(tr)) if len(tr) > 2 else 0
    return dict(trades=len(tr), mean_bp=round(tr.mean() * 1e4, 1), hit=round((tr > 0).mean() * 100), sharpe=round(sh, 2), t=round(t, 2),
                cagr=round(((1 + r).prod() ** (252 / len(r)) - 1) * 100, 1))
for s in SYMS:
    o, c = O[s].dropna(), C[s].dropna()
    pc = c.shift(1)
    gap = o / pc - 1
    oc = c / o - 1
    sd = c.pct_change().rolling(20).std().shift(1)
    for side in ("down->long", "up->short"):
        for g in ("0.5%", "1.0%", "1.5%", "z>1"):
            if g == "z>1": sig = (gap < -sd) if side.startswith("down") else (gap > sd)
            else:
                gv = float(g[:-1]) / 100
                sig = (gap < -gv) if side.startswith("down") else (gap > gv)
            sgn = 1 if side.startswith("down") else -1
            r = (sgn * oc - COST).where(sig, 0.0)
            for per, a, b in (("2000-12", "2000", "2012"), ("2013-26", "2013", "2026")):
                rows.append(dict(sym=s, side=side, gap=g, period=per, **stats(r[a:b])))
df = pd.DataFrame(rows)
both = df.pivot_table(index=["sym", "side", "gap"], columns="period", values=["sharpe", "t"]).round(2)
passed = both[(both[("sharpe", "2000-12")] >= 0.8) & (both[("sharpe", "2013-26")] >= 0.8) & (both[("t", "2000-12")] >= 2) & (both[("t", "2013-26")] >= 2)]
# gross (no cost) mean for context
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "m3_gap_reversal.md")
with open(out, "w") as f:
    f.write("# Opening-gap reversal (open->close) on QQQ/SPY/SMH/XLK/IWM (17 Dec 2026, run K)\n\n")
    f.write(__doc__.split("\n", 1)[1] + "\n\n")
    f.write(df.to_markdown(index=False) + "\n\n")
    f.write(f"Variants passing in both halves: {len(passed)} of {len(both)}\n\n")
    if len(passed): f.write(passed.to_markdown() + "\n")
print(df.sort_values("t", ascending=False).head(15).to_string()); print("passed", len(passed), "of", len(both))
print(passed)
