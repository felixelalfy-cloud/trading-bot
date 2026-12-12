"""12 Dec 2026: export the 50k PAPER engine (tools/bf_live.py) for the "Bot 50k" tab of the Argentina dashboard.
Reads only repo files (state/bf_ledger.json, logs/bf_live/*_fills.csv) + QQQ closes from yfinance. No keys needed.
Writes into OUT_DIR:
  bot50k_equity.csv  date, bot, qqq        (QQQ = what 50,000 in QQQ from the bot's start date would be worth)
  bot50k_trades.csv  date, strategy, symbol, side, qty, price, value
  bot50k_open.csv    symbol, strategy, since, days_held, exit_rule
Usage: python3 tools/bot50k_export.py OUT_DIR
"""
import os, sys, json, glob, csv
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = {"mrd": "Dip-buy (QQQ/SMH/XLK)", "tom": "Gold month-turn (GLD)", "pead": "Earnings jump (PEAD)",
         "peadw": "Earnings jump, strong only (239 more stocks)", "rot": "Bond/gold rotation (TLT/IAU)",
         "tme": "Treasury month-end (VGLT, last 3 days)", "auct": "Pre-auction bond SHORT (SPTL, 5 days before each 30y auction)"}
EXIT = {"mrd": "sells when the dip is over (usually next day)", "tom": "sells on the 3rd trading day of the month",
        "peadw": "sells after 40 trading days", "rot": "re-checked at each month end (better 6-month trend of TLT/IAU, else cash)",
        "pead": "sells after 40 trading days",
        "tme": "sells on the last trading day of the month",
        "auct": "buys back (covers) on the 30-year auction day"}


def main(out):
    os.makedirs(out, exist_ok=True)
    L = json.load(open(os.path.join(ROOT, "state/bf_ledger.json")))
    start = L.get("start_date") or min(L.get("equity_close", {"9999": 0}))
    eq = {d: v for d, v in sorted(L.get("equity_close", {}).items()) if d >= start}
    # QQQ benchmark scaled to the bot's starting equity
    q = {}
    try:
        import yfinance as yf
        px = yf.download("QQQ", start=start, auto_adjust=True, progress=False)["Close"]
        px = px.iloc[:, 0] if hasattr(px, "columns") else px
        q = {str(i.date()): float(v) for i, v in px.items()}
    except Exception as e:
        print("QQQ fetch failed:", e)
    base_eq = float(L.get("start_equity") or 50000)
    q0 = q.get(start) or (q[min(q)] if q else None)
    with open(os.path.join(out, "bot50k_equity.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["date", "bot", "qqq"])
        for d, v in eq.items():
            qq = round(base_eq * q[d] / q0, 2) if q0 and d in q else ""
            w.writerow([d, round(float(v), 2), qq])
    # trades
    rows = []
    for p in sorted(glob.glob(os.path.join(ROOT, "logs/bf_live/*_fills.csv"))):
        d = os.path.basename(p)[:10]
        if d < start: continue
        for r in csv.DictReader(open(p)):
            sid = r.get("sid") or ""
            rows.append([d, NAMES.get(sid, sid or "?"), r["sym"], r["side"], int(float(r["qty"])), round(float(r["px"]), 2),
                         round(float(r["qty"]) * float(r["px"]), 2)])
    with open(os.path.join(out, "bot50k_trades.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["date", "strategy", "symbol", "side", "qty", "price", "value"]); w.writerows(rows)
    # open positions
    with open(os.path.join(out, "bot50k_open.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["symbol", "strategy", "since", "days_held", "exit_rule"])
        for sym, r in sorted(L.get("open_daily", {}).items()):
            sid = r.get("sid", "")
            w.writerow([sym, NAMES.get(sid, sid), r.get("since", ""), r.get("days", 0), EXIT.get(sid, "")])
    print(f"OK equity {len(eq)} days, trades {len(rows)}, open {len(L.get('open_daily', {}))}, start {start}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/bot50k")
