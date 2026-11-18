# 18 Nov 2026 - builds the CSV files for Felix's "Trading HQ" dashboard (Claude artifact, Data type).
# Usage: python3 tools/hq_export.py <out_dir>   (reads only files in this repo, no network)
import csv, json, os, re, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/hq"
os.makedirs(OUT, exist_ok=True)


def load(p, default=None):
    try:
        return json.load(open(os.path.join(REPO, p)))
    except Exception:
        return default


def write(name, rows, cols):
    with open(os.path.join(OUT, name), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def md_table(path, header_start):
    """Rows of the first markdown table whose header line starts with header_start."""
    try:
        lines = open(os.path.join(REPO, path)).read().splitlines()
    except Exception:
        return []
    out, cols = [], None
    for ln in lines:
        if cols is None:
            if ln.startswith(header_start):
                cols = [c.strip() for c in ln.strip("|").split("|")]
            continue
        if not ln.startswith("|"):
            break
        cells = [c.strip().replace("**", "") for c in ln.strip("|").split("|")]
        if set("".join(cells)) <= set("-: "):
            continue
        out.append(dict(zip(cols, cells)))
    return out


def num(s):
    try:
        return float(str(s).replace("+", "").replace("$", "").replace(",", "").replace("%", ""))
    except Exception:
        return None


# 1) daily P&L of the Claude bot
daily = load("state/claude_daily.json", {})
cum, rows = 0.0, []
for d, v in sorted(daily.items()):
    cum += float(v)
    rows.append({"date": d, "pnl": round(float(v), 2), "cumulative": round(cum, 2)})
write("daily.csv", rows, ["date", "pnl", "cumulative"])

# 2) live scorecard per setup tag and trade list
tags = md_table("logs/live_scorecard.md", "| Tag |")
write("tags.csv", [{"tag": r.get("Tag"), "trades": num(r.get("Trades")), "total_r": num(r.get("Total R")),
                    "avg_r": num(r.get("Avg R")), "win_pct": num(r.get("Win %")),
                    "usd": num(r.get("$ (planned risk)"))} for r in tags if r.get("Tag") != "all"],
      ["tag", "trades", "total_r", "avg_r", "win_pct", "usd"])
trades = md_table("logs/live_scorecard.md", "| Day | Time | Tag |")
write("trades.csv", [{"day": r.get("Day"), "time_ny": r.get("Time"), "tag": r.get("Tag"), "symbol": r.get("Symbol"),
                      "side": r.get("Side"), "r": num(r.get("R")), "usd": num(r.get("$")), "exit": r.get("Exit")}
                     for r in trades], ["day", "time_ny", "tag", "symbol", "side", "r", "usd", "exit"])

# 3) status: one row of headline numbers
s = load("state/claude_status.json", {})
x = load("ideas/risk_x.json", {})
reg = load("ideas/regime.json", {})
last5 = [v for k, v in sorted(daily.items())][-5:]
write("status.csv", [{
    "updated_ny": s.get("updated_ny"), "equity": s.get("equity"),
    "claude_today": round(s.get("claude_pnl_today") or 0, 2), "claude_total": round(s.get("claude_pnl_total") or 0, 2),
    "swing_total": round(s.get("swing_pnl_total") or 0, 2), "x": x.get("X"), "event_risk": x.get("event_risk"),
    "event_dir": x.get("event_dir"), "news_note": x.get("news_note"), "regime_mode": reg.get("mode"),
    "regime_size": reg.get("size_mult"), "trend_a_on": reg.get("plan_ok"), "regime_reason": reg.get("reason"),
    "last5_sum": round(sum(last5), 2), "brake_on": sum(last5) <= -500, "halted_today": s.get("halted_today"),
}], ["updated_ny", "equity", "claude_today", "claude_total", "swing_total", "x", "event_risk", "event_dir", "news_note",
     "regime_mode", "regime_size", "trend_a_on", "regime_reason", "last5_sum", "brake_on", "halted_today"])

# 4) open positions
write("positions.csv", [{"symbol": p["symbol"], "qty": p["qty"], "avg": round(p["avg"], 2), "price": round(p["price"], 2),
                         "pnl": round(p["pnl"], 2)} for p in s.get("claude_positions", [])],
      ["symbol", "qty", "avg", "price", "pnl"])

# 5) events (from the regime agent)
write("events.csv", [{"event": e} for e in reg.get("events", [])], ["event"])

# 6) virtual evaluations (forward test on real NQ candles)
ev = load("state/eval_forward.json", {})
rows = []
for name in ("ORB", "TREND", "CLAUDE"):
    acc = ev.get(name) or {}
    a = list(acc.get("attempts") or [])
    if acc.get("cur"):
        a.append(dict(acc["cur"], result="running"))
    for at in a:
        rows.append({"account": name, "attempt": at.get("no"), "start": at.get("start"), "days": at.get("days"),
                     "pnl": round((at.get("bal") or 50000) - 50000, 2), "result": at.get("result") or at.get("status") or "running"})
write("evals.csv", rows, ["account", "attempt", "start", "days", "pnl", "result"])

# 7) shadow (skipped ideas)
sh = md_table("logs/shadow_score.md", "| Day |")
write("shadow.csv", [{"day": r.get("Day"), "time_ny": r.get("Time"), "symbol": r.get("Symbol"), "tag": r.get("Tag"),
                      "r": num(r.get("R")), "why_skipped": r.get("Why skipped")} for r in sh],
      ["day", "time_ny", "symbol", "tag", "r", "why_skipped"])
print("OK hq", OUT, sorted(os.listdir(OUT)))
