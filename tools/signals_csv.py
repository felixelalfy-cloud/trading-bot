"""Build hq/signals.csv for the Argentina 'Signals' tab from the EVAL SIGNAL issues (GitHub REST via gh). 23 Nov 2026."""
import json, re, subprocess, sys, csv, datetime as dt
from zoneinfo import ZoneInfo
out = sys.argv[1] if len(sys.argv) > 1 else "hq/signals.csv"
raw = subprocess.run(["gh", "api", "repos/felixelalfy-cloud/trading-bot/issues?state=all&per_page=60"], capture_output=True, text=True).stdout
rows = []
for it in json.loads(raw or "[]"):
    t, b = it.get("title", ""), it.get("body", "") or ""
    if "EVAL SIGNAL" not in t or "TEST" in t:
        continue
    when = dt.datetime.fromisoformat(it["created_at"].replace("Z", "+00:00")).astimezone(ZoneInfo("Europe/Berlin"))
    m = re.search(r"(BUY|SELL) (\d+) MNQ - stop ([\d.]+) pts, target ([\d.]+) pts", t)
    setup = (re.search(r"Setup: (\w+)", b) or [None, "ORB30" if "ORB" in t else ""])[1]
    why = (re.search(r"Setup: \w+ - (.*)", b) or [None, ""])[1]
    risk = (re.search(r"Risk ~\$(\d+)", b) or [None, ""])[1]
    if m:
        side, n, sp, tp = m.group(1), int(m.group(2)), float(m.group(3)), float(m.group(4))
        rows.append(dict(date=when.strftime("%Y-%m-%d"), time_berlin=when.strftime("%H:%M"), setup=setup or "", side=side, contracts=n,
                         stop_pts=sp, stop_ticks=int(sp * 4), target_pts=tp, target_ticks=int(tp * 4), risk_usd=risk, why=("PAPER - do not place. " if "PAPER" in t else "") + why.strip(), link=it["html_url"]))
    else:
        rows.append(dict(date=when.strftime("%Y-%m-%d"), time_berlin=when.strftime("%H:%M"), setup=("TREND11" if "TREND11" in t else "ORB30"), side="NONE",
                         contracts=0, stop_pts="", stop_ticks="", target_pts="", target_ticks="", risk_usd="", why=b.strip()[:200], link=it["html_url"]))
cols = ["date", "time_berlin", "setup", "side", "contracts", "stop_pts", "stop_ticks", "target_pts", "target_ticks", "risk_usd", "why", "link"]
with open(out, "w", newline="") as fh:
    w = csv.DictWriter(fh, cols); w.writeheader(); [w.writerow(r) for r in sorted(rows, key=lambda r: r["date"] + r["time_berlin"], reverse=True)]
print(f"OK {len(rows)} signals -> {out}")
