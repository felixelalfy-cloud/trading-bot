"""12 Dec 2026 (M7, NO ORDERS): order tickets for the bond-calendar trades on CME Micro 30-Year Yield futures, for Felix to place
by hand IF he decides to (research/mission/m7_auct_micro_yield.md, m7_tme_micro_yield.md). Paper versions run in the engine
(auct from 6 Jan 2027, tme from 28 Dec 2026); real money only after they show it live.
  auct: BUY 1 yield future (bet: 30y yield rises) at ~15:50 New York on trading day -5 before each 30y auction, SELL at ~15:50 on the auction day.
  tme : SELL 1 yield future (bet: 30y yield falls) at ~15:50 NY on the 4th-last trading day of the month, BUY back at ~15:50 on the last trading day.
Times are printed in Berlin time (DST-safe). Usage: python tools/yield_ticket.py [n]"""
import os, sys, json
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import auction_dates

NY, BER = ZoneInfo("America/New_York"), ZoneInfo("Europe/Berlin")


def berlin(d, hhmm=(15, 50)):
    return datetime.combine(d, time(*hhmm), NY).astimezone(BER).strftime("%a %d %b %H:%M")


def tickets(today, n=6):
    dates = [date.fromisoformat(x) for x in json.load(open(auction_dates.OUT))["dates"]]
    td = auction_dates.nyse_days(today - timedelta(days=10), max(dates + [today]) + timedelta(days=60))
    out = []
    for a in dates:                                  # auction windows (overlapping ones merge into one hold)
        if a in td and a >= today:
            i = td.index(a); out.append(("auct", td[i - 5], a, "BUY", "SELL"))
    months = sorted({(d.year, d.month) for d in td if d >= today})
    for y, m in months:
        md = [d for d in td if (d.year, d.month) == (y, m)]
        if len(md) >= 4 and md[-1] >= today and md[-1] <= td[-1] - timedelta(days=5): out.append(("tme", md[-4], md[-1], "SELL", "BUY"))
    out.sort(key=lambda x: x[1])
    merged = []
    for t in out:                                    # auct windows that touch/overlap -> one position (roll)
        if merged and t[0] == "auct" and merged[-1][0] == "auct" and t[1] <= merged[-1][2]:
            merged[-1] = ("auct", merged[-1][1], t[2], "BUY", "SELL"); continue
        merged.append(t)
    return [t for t in merged if t[2] >= today][:n]


def report(today=None, n=6):
    today = today or date.today()
    rows = ["| trade | open (Berlin) | close (Berlin) | contract |", "|---|---|---|---|"]
    for k, o, c, s1, s2 in tickets(today, n):
        what = "auction short" if k == "auct" else "month-end long bonds"
        rows.append(f"| {what} | {s1} 1 @ market, {berlin(o)} | {s2} 1 @ market, {berlin(c)} | CME Micro 30-Year Yield, front month |")
    note = ("\n\nRisk per contract: 10 USD per 0.01% of yield; a 20 bp move = 200 USD. Check at IBKR first: futures permission, "
            "contract expiry (do not hold into expiry), margin. If an auct and a tme window overlap, they offset (net 0).")
    return "\n".join(rows) + note


if __name__ == "__main__":
    print(report(n=int(sys.argv[1]) if len(sys.argv) > 1 else 6))
