"""12 Dec 2026 (M7, NO ORDERS): order tickets for the bond-calendar trades on CME Micro 30-Year Yield futures, for Felix to place
by hand IF he decides to (research/mission/m7_auct_micro_yield.md, m7_tme_micro_yield.md). Paper versions run in the engine
(auct from 6 Jan 2027, tme from 28 Dec 2026); real money only after they show it live.
  auct: BUY 1 yield future (bet: 30y yield rises) at ~15:50 New York on trading day -5 before each 30y auction, SELL at ~15:50 on the auction day.
  tme : SELL 1 5-Year Yield future (5YY: biggest month-end move along the curve, -3.1 bp t -5.5 in 2006-26, -2.9 bp t -3.6 in 1986-2005;
        per contract Sharpe 1.12 / 0.59; research/mission/m3_tme_curve.md, m7_tme_curve_contract.md) (bet: 30y yield falls) at ~15:50 NY on the 4th-last trading day of the month, BUY back at ~15:50 on the last trading day.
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


FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS30"
FRED10 = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS5"   # tme leg uses the 5y yield (name kept)


def shadow(yields, start="2026-12-14", cost=3.7, y10=None):
    """Forward record (no orders): P&L in USD of 1 contract per finished window from daily 30y yields (pd.Series, percent).
    Window close-to-close in the yield series; yields missing on a window day -> that window is skipped."""
    import pandas as pd
    y = yields.dropna(); y = y[y.index >= pd.Timestamp(start) - pd.Timedelta(days=15)]
    res = []
    if len(y) < 2: return res
    last = y.index[-1].date()
    for k, o, c, s1, _ in tickets(pd.Timestamp(start).date() - timedelta(days=0), 200):
        if c > last or o < pd.Timestamp(start).date(): continue
        yy = y10.dropna() if (k == "tme" and y10 is not None) else y
        if pd.Timestamp(o) not in yy.index or pd.Timestamp(c) not in yy.index: continue
        dy = (yy[pd.Timestamp(c)] - yy[pd.Timestamp(o)]) * 100
        res.append((k, o, c, round((dy if s1 == "BUY" else -dy) * 10 - cost, 1)))
    return res


def shadow_line(start="2026-12-14"):
    try:
        import pandas as pd
        y = pd.read_csv(FRED, index_col=0, parse_dates=True).iloc[:, 0].apply(pd.to_numeric, errors="coerce")
        y10 = pd.read_csv(FRED10, index_col=0, parse_dates=True).iloc[:, 0].apply(pd.to_numeric, errors="coerce")
    except Exception as e:
        return f"Yield-futures shadow: no FRED data ({e})."
    r = shadow(y, start, y10=y10)
    if not r: return f"Yield-futures shadow (1 contract per trade, after 3.7 USD costs) since {start}: no finished window yet."
    return (f"Yield-futures shadow (1 contract per trade, after costs) since {start}: {sum(x[3] for x in r):+.0f} USD over {len(r)} windows ("
            + ", ".join(f"{k} {c:%d %b} {p:+.0f}" for k, o, c, p in r[-6:]) + ").")


def report(today=None, n=6):
    today = today or date.today()
    rows = ["| trade | open (Berlin) | close (Berlin) | contract |", "|---|---|---|---|"]
    for k, o, c, s1, s2 in tickets(today, n):
        what = "auction short" if k == "auct" else "month-end long bonds"
        con = "CME 30-Year Yield (30Y), front month" if k == "auct" else "CME 5-Year Yield (5YY), NEXT month (front expires on the exit day)"
        rows.append(f"| {what} | {s1} 1 @ market, {berlin(o)} | {s2} 1 @ market, {berlin(c)} | {con} |")
    note = ("\n\nSpecs (CME, checked 12 Dec 2026): yield futures 2YY/5YY/10Y/30Y, 10 USD per bp, tick 0.1 bp = 1 USD, cash-settled, "
            "2 monthly contracts listed, last trade = last business day of the month (BrokerTec 15:00 ET fix). "
            "Check at IBKR first: futures permission, margin, fees. A 20 bp move = 200 USD per contract.")
    return "\n".join(rows) + note + "\n\n" + shadow_line()


if __name__ == "__main__":
    print(report(n=int(sys.argv[1]) if len(sys.argv) > 1 else 6))
