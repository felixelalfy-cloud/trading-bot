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
# 9 Dec 2026: the Claude bot + swing are OFF since 7 Dec; the live paper system is bf_live 'mrd' (virtual $50k ledger).
bf = load("state/bf_ledger.json", {}) or {}
bf_days = bf.get("days", {}) or {}
bf_eq = bf.get("equity_close", {}) or {}
bf_last = sorted(bf_eq)[-1] if bf_eq else None
write("status.csv", [{
    "mrd_equity": bf_eq.get(bf_last) if bf_last else None, "mrd_last_day": bf_last,
    "mrd_today": bf_days.get(bf_last) if bf_last else None, "mrd_total": bf.get("realized"),
    "mrd_days": len(bf_days), "mrd_open": " ".join(sorted(bf.get("open_daily", {}) or {})) or "none",
    "updated_ny": s.get("updated_ny"), "equity": s.get("equity"),
    "claude_today": round(s.get("claude_pnl_today") or 0, 2), "claude_total": round(s.get("claude_pnl_total") or 0, 2),
    "swing_total": round(s.get("swing_pnl_total") or 0, 2), "x": x.get("X"), "event_risk": x.get("event_risk"),
    "event_dir": x.get("event_dir"), "news_note": x.get("news_note"), "regime_mode": reg.get("mode"),
    "regime_size": reg.get("size_mult"), "trend_a_on": reg.get("plan_ok"), "regime_reason": reg.get("reason"),
    "last5_sum": round(sum(last5), 2), "brake_on": sum(last5) <= -500, "halted_today": s.get("halted_today"),
}], ["updated_ny", "equity", "claude_today", "claude_total", "swing_total", "x", "event_risk", "event_dir", "news_note",
     "regime_mode", "regime_size", "trend_a_on", "regime_reason", "last5_sum", "brake_on", "halted_today",
     "mrd_equity", "mrd_last_day", "mrd_today", "mrd_total", "mrd_days", "mrd_open"])

# 4) open positions
write("positions.csv", [{"symbol": p["symbol"], "qty": p["qty"], "avg": round(p["avg"], 2), "price": round(p["price"], 2),
                         "pnl": round(p["pnl"], 2)} for p in s.get("claude_positions", [])]
      + [{"symbol": f"{str(rec.get('sid') or 'mrd').upper()} {sym} (since {rec.get('since')})", "qty": None, "avg": None, "price": None, "pnl": None}
         for sym, rec in sorted((bf.get("open_daily", {}) or {}).items())],
      ["symbol", "qty", "avg", "price", "pnl"])

# 5) events (from the regime agent)
# 19 Nov 2026: plus the night worker's calendar (hq/events_upcoming.csv); past days are dropped, next 5 days kept.
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
_today = datetime.now(ZoneInfo("Europe/Berlin")).date()   # night run: Berlin date = the coming trading day
ev_rows = []
try:
    for r in csv.DictReader(open(os.path.join(REPO, "hq", "events_upcoming.csv"))):
        d = datetime.strptime(r["date_ny"], "%Y-%m-%d").date()
        if _today <= d <= _today + timedelta(days=8):
            ev_rows.append({"event": f"{d:%a %d %b} {r['time_ny']} NY - {r['event']}"})
except Exception as e:
    print("events_upcoming.csv not read:", e)
if reg.get("date") == str(_today):
    ev_rows += [{"event": "Regime agent: " + e} for e in reg.get("events", [])]
write("events.csv", ev_rows, ["event"])

# 6) virtual evaluations (forward test on real NQ candles)
ev = load("state/eval_forward.json", {})
rows = []
for name in ("ORB", "ORBG", "TREND", "CLAUDE"):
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

# 8) market, news and replay bars (made by the "HQ data" GitHub workflow, tools/hq_fetch.py)
import shutil
for f in ("market.csv", "news.csv", "replay.csv", "mytrades_tv.csv", "coach.csv", "news_brief.csv"):
    src = os.path.join(REPO, "hq", f)
    if os.path.exists(src):
        shutil.copy(src, os.path.join(OUT, "mytrades.csv" if f == "mytrades_tv.csv" else f))

# 9) real-money readiness: plain checks on the live paper record (Felix decides; nothing here trades real money)
vals = [float(v) for k, v in sorted(daily.items())]
traded_days = [v for v in vals if v != 0]
cum = peak = dd = 0.0
for v in vals:
    cum += v; peak = max(peak, cum); dd = min(dd, cum - peak)
best_tag = max(((r.get("Tag"), num(r.get("Trades")) or 0, num(r.get("Avg R")) or 0) for r in tags if r.get("Tag") != "all"),
               key=lambda t: (t[1] >= 20, t[2]), default=("-", 0, 0))
checks = [
    ("Paper trading days with trades", ">= 60", len(traded_days), len(traded_days) >= 60),
    ("Claude bot P&L, last 40 trading days", "> $0", round(sum(vals[-40:]), 0), sum(vals[-40:]) > 0),
    ("Worst drop from a high (max drawdown)", "smaller than -$2,500", round(dd, 0), dd > -2500),
    ("A setup with 20+ live trades and avg > +0.10R", "yes", f"{best_tag[0]}: {int(best_tag[1])} trades, {best_tag[2]:+.2f}R", best_tag[1] >= 20 and best_tag[2] > 0.10),
    ("Beats the swing bot (buy-and-hold style) over the same time", "yes", round((s.get('claude_pnl_total') or 0) - (s.get('swing_pnl_total') or 0), 0), (s.get('claude_pnl_total') or 0) > (s.get('swing_pnl_total') or 0)),
]
write("readiness.csv", [{"check": c, "target": t, "now": n, "met": "yes" if ok else "no"} for c, t, n, ok in checks],
      ["check", "target", "now", "met"])
print("OK hq extra", sorted(os.listdir(OUT)))
