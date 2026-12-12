"""12 Dec 2026: bf_scorecard round trips must pair overnight MRD / 40-day PEAD trades across days, by sleeve."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import pandas as pd, bf_scorecard as sc
ok = True
def check(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
f = pd.DataFrame([
    dict(day="2026-12-14", sid="mrd", sym="QQQ", side="buy", qty=10, px=500.0, cid="bf1214-mrd-QQQ-b1"),
    dict(day="2026-12-15", sid="mrd", sym="QQQ", side="sell", qty=10, px=505.0, cid="bf1215-mrd-QQQ-x1"),
    dict(day="2026-12-14", sid="pead", sym="AAPL", side="buy", qty=20, px=200.0, cid="bf1214-pead-AAPL-b2"),
    dict(day="2026-12-16", sid="mrd", sym="QQQ", side="buy", qty=5, px=490.0, cid="bf1216-mrd-QQQ-b1"),
])
rt = sc.round_trips(f)
check("one closed trip (QQQ, +50)", len(rt) == 1 and rt.iloc[0].pnl == 50.0 and rt.iloc[0].sleeve == "mrd")
check("open AAPL PEAD and new QQQ not counted", set(rt.sym) == {"QQQ"})
eq = pd.Series([50000, 50500, 50000.0])
r, dd, sh = sc.stats(eq)
check("stats: ret 0, dd -0.99%", abs(r) < 1e-9 and abs(dd + 0.990) < 0.01)
cl = pd.DataFrame({"QQQ": [499.0, 506.0], "AAPL": [200.0, 201.0]}, index=["2026-12-14", "2026-12-15"])
q = sc.slippage(f.iloc[:3], cl)
check("buy 500 vs close 499 -> +20.0 bp (paid more)", abs(q.iloc[0].bp - 20.04) < 0.05)
check("sell 505 vs close 506 -> +19.8 bp (got less)", abs(q[q.side == "sell"].iloc[0].bp - 19.76) < 0.05)
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
