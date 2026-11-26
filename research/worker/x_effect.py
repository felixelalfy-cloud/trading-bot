"""Live check: does the daily risk multiplier X put more size on better days? (paper Claude bot, scorecard R)."""
import csv, re, os, statistics as st
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
xs = {}
for r in csv.DictReader(open(os.path.join(ROOT, "logs/risk_x_log.csv"))):
    xs.setdefault(r["date"], []).append(float(r["X"]))
rows = []
for line in open(os.path.join(ROOT, "logs/live_scorecard.md")):
    m = re.match(r"\| (2026-\d\d-\d\d) \| (\d\d:\d\d) \| (\S+) \| (\S+) \| (\S) \| ([+-]\d+\.\d+) \|", line)
    if m and m.group(3) != "TREND-A":
        d = m.group(1); R = float(m.group(6))
        if "never" in line: continue
        x = st.mean(xs[d]) if d in xs else None
        rows.append((d, m.group(3), R, x))
have = [r for r in rows if r[3] is not None]
print("non-TREND-A filled trades", len(rows), "with X", len(have))
lo = [r[2] for r in have if r[3] <= 0.35]; hi = [r[2] for r in have if r[3] > 0.35]
print(f"X<=0.35: n{len(lo)} avgR {st.mean(lo):+.2f} sum {sum(lo):+.2f}")
print(f"X>0.35:  n{len(hi)} avgR {st.mean(hi):+.2f} sum {sum(hi):+.2f}")
w = sum(r[2]*r[3] for r in have); mx = st.mean(r[3] for r in have)
print(f"R weighted by X {w:+.2f} vs flat X {mx:.2f}: {sum(r[2] for r in have)*mx:+.2f}  (in units of base-risk R)")
for d in sorted(set(r[0] for r in have)):
    dr = [r[2] for r in have if r[0]==d]
    print(d, f"X {st.mean(xs[d]):.2f}", f"n{len(dr)} R {sum(dr):+.2f}")
