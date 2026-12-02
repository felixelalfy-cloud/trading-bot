"""2 Dec 2026: live + shadow ideas by decision slot (09:52 / 11:52 / 14:52) and tag family. Same scorer as live_scorecard."""
import csv, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "tools"))
import live_scorecard as L
import pandas as pd
rows = []
for r in L.placed_trades():
    R, _ = L.score(r["sym"], r["day"], r["t"], r["long"], r["kind"], r["entry"], r["stop"], r["target"])
    if R is None: continue
    rows.append(dict(src="taken", day=r["day"], t=r["t"], tag=r["tag"], R=R))
for r in csv.DictReader(open(os.path.join(L.ROOT, "ideas", "shadow.csv"))):
    if r["symbol"] in ("NQ", "MNQ", "ES"): continue
    try: lv = [float(r[k]) for k in ("entry", "stop", "target")]
    except ValueError: continue
    R, _ = L.score(r["symbol"], r["date"], r["time_ny"], r["side"].lower() in ("buy", "long"), "market", *lv)
    if R is None: continue
    rows.append(dict(src="skipped", day=r["date"], t=r["time_ny"], tag=r["tag"], R=R))
df = pd.DataFrame(rows)
def slot(t):
    h, m = map(int, t.split(":")); x = h*60+m
    return "09:5x" if x < 11*60 else ("11:5x" if x < 14*60 else "14:5x")
df["slot"] = df.t.map(slot)
df["fam"] = df.tag.map(lambda t: "news" if t in ("news", "newsreact", "event") else ("short_rs" if t in ("weak_S", "rs") else "other"))
pd.set_option("display.width", 200)
print(df.groupby(["fam", "slot"]).R.agg(["size", "sum", "mean"]).round(2))
print(df.groupby(["slot"]).R.agg(["size", "sum", "mean"]).round(2))
nw = df[df.fam == "news"]
print("news family by slot x src"); print(nw.groupby(["slot", "src"]).R.agg(["size", "sum", "mean"]).round(2))
days = sorted(nw.day.unique()); half = days[len(days)//2]
nw = nw.assign(h=["1st" if d < half else "2nd" for d in nw.day])
print("news family by slot x half"); print(nw.groupby(["slot", "h"]).R.agg(["size", "sum", "mean"]).round(2))
