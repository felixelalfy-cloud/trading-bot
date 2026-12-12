"""12 Dec 2026: pre-auction Treasury short sleeve 'auct': short SPTL from 15:50 on trading day -5 to 15:50 on the 30-year
auction day (research/mission/m3_auction_*.md). Window math, catch-up, one trade per auction, exit, live config."""
import os, sys, json, types
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
os.environ.setdefault("ALPACA_KEY", "x"); os.environ.setdefault("ALPACA_SECRET", "y")
os.environ["BF_DRY"] = "true"
import pandas as pd, bf_live, auction_dates
from datetime import date

ok = True
def check(name, cond):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name)

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
HOL = {date(2027, 1, 1), date(2027, 1, 18), date(2027, 2, 15)}
td = [d.date() for d in pd.bdate_range("2026-12-28", "2027-02-26") if d.date() not in HOL]
A = [date(2027, 1, 13), date(2027, 2, 11), date(2027, 2, 18)]
e = bf_live.Engine.__new__(bf_live.Engine)
# Jan 13 (Wed) auction: day -5 = Wed 6 Jan (1 Jan holiday does not matter here)
check("6 Jan = day -5 -> enter, auction 13 Jan", e.auct_window(date(2027, 1, 6), td, A) == (True, date(2027, 1, 13), False))
check("5 Jan -> nothing", e.auct_window(date(2027, 1, 5), td, A)[0] is False)
check("8 Jan -> catch-up window", e.auct_window(date(2027, 1, 8), td, A) == (True, date(2027, 1, 13), True))
check("13 Jan (auction day) -> no entry", e.auct_window(date(2027, 1, 13), td, A)[0] is False)
check("14 Jan -> nothing", e.auct_window(date(2027, 1, 14), td, A)[0] is False)
check("4 Feb = day -5 of 11 Feb", e.auct_window(date(2027, 2, 4), td, A) == (True, date(2027, 2, 11), False))
check("11 Feb (bond auction day) is inside the 18 Feb TIPS window (15 Feb holiday)", e.auct_window(date(2027, 2, 11), td, A) == (True, date(2027, 2, 18), True))
check("10 Feb belongs to the 11 Feb window (held, roll happens on 11 Feb)", e.auct_window(date(2027, 2, 10), td, A) == (True, date(2027, 2, 11), True))
check("auction outside the calendar is ignored", e.auct_window(date(2027, 2, 25), td, [date(2027, 3, 11)])[0] is False)
check("no dates -> nothing", e.auct_window(date(2027, 1, 6), td, [])[0] is False)
# 18 Jan holiday: auction Thu 21 Jan -> day -5 = Wed 13 Jan (skips the holiday)
check("holiday inside the window is skipped", e.auct_window(date(2027, 1, 13), td, [date(2027, 1, 21)]) == (True, date(2027, 1, 21), False))

cfg = json.load(open(os.path.join(ROOT, "research/brute/live_tomorrow.json")))
sts = [s for s in cfg["strategies"] if s["id"] == "auct"]
check("live config has auct", len(sts) == 1)
st = sts[0]
check("auct: kind auct, w 0.5, pre 5, SPTL first", st["kind"] == "auct" and st["p"]["w"] == 0.5 and st["p"]["pre"] == 5 and st["symbols"][0] == "SPTL")
others = {s for x in cfg["strategies"] if x["id"] != "auct" for s in x["symbols"]}
check("auct symbols used by no other sleeve", not (set(st["symbols"]) & others))
check("auct is last in config (gross cap shrinks it first)", cfg["strategies"][-1]["id"] == "auct")
check("max_open >= MRD 3 + PEAD 5 + ROT 1 + TME 1 + AUCT 1", cfg.get("max_open", 40) >= 11)
dates = json.load(open(os.path.join(ROOT, st["p"]["dates_file"])))["dates"]
check("dates file has 13 Jan 2027 and is sorted", "2027-01-13" in dates and dates == sorted(dates))

# parser on a fake PDF text line
txt = ("30-Year BOND      R         Thu, Jan 07, 2027     Wed, Jan 13, 2027          Fri, Jan 15, 2027      Wed, Nov 15, 2056\n"
       "30-Year TIPS          T     Thu, Feb 11, 2027      Thu, Feb 18, 2027         Fri, Feb 26, 2027\n"
       "20-Year BOND      R         Thu, Jan 14, 2027     Wed, Jan 20, 2027          Fri, Jan 22, 2027\n")
check("parser: auction column of 30y bond + TIPS only", auction_dates.parse(txt) == ["2027-01-13", "2027-02-18"])

# full flow (DRY)
def fresh(day, ledger=None):
    e.cfg = {"name": "t", "virtual_equity": 50000, "max_open": 11, "strategies": [st]}
    e.today = day; e.done = set(); e.open = {}; e.n_orders = 0; e.tag = "bf"; e.shift = 0; e._tdays = td; e._auct = A
    e.ledger = ledger if ledger is not None else {"open_daily": {}, "days": {}}
    e.equity = lambda: 50000.0; e.price = lambda s: 25.0; e.fit_gross = lambda n, sid, sym: n
    e.s_auct(st, 15 * 60 + 50, st["p"])
fresh(date(2027, 1, 6))
o = e.open.get("SPTL", {})
check("6 Jan: SHORT SPTL 1000 shares (50% of 50k / 25)", o.get("side") == -1 and o.get("qty") == 1000)
check("ledger exit 2027-01-13, auct_last set", e.ledger["open_daily"]["SPTL"]["exit"] == "2027-01-13" and e.ledger["auct_last"]["auct"] == "2027-01-13")
L = e.ledger
e.today = date(2027, 1, 7); e.done = set(); e.s_auct(st, 15 * 60 + 50, st["p"])
check("no second entry while held", e.ledger["open_daily"]["SPTL"]["since"] == "2027-01-06")
e.today = date(2027, 1, 8); e.done = set(); e.time_exits(15 * 60 + 59); e.tom_exits(15 * 60 + 50)
check("held through 8 Jan (time_exits + tom_exits)", "SPTL" in e.open and "SPTL" in e.ledger["open_daily"])
e.today = date(2027, 1, 13); e.done = set(); e.tom_exits(15 * 60 + 50)
check("covered on the auction day", "SPTL" not in e.open and "SPTL" not in e.ledger["open_daily"])
e.done = set(); e.s_auct(st, 15 * 60 + 50, st["p"])
check("no re-entry on the auction day", "SPTL" not in e.open)
fresh(date(2027, 2, 4))
check("4 Feb: short for the 11 Feb auction", e.ledger["open_daily"]["SPTL"]["exit"] == "2027-02-11")
e.today = date(2027, 2, 11); e.done = set(); e.tom_exits(15 * 60 + 50)
check("11 Feb: 18 Feb TIPS window starts -> short rolled, not covered", "SPTL" in e.open and e.ledger["open_daily"]["SPTL"]["exit"] == "2027-02-18" and e.ledger["auct_last"]["auct"] == "2027-02-18")
e.done = set(); e.s_auct(st, 15 * 60 + 50, st["p"])
check("no extra entry on the roll day", e.open["SPTL"]["qty"] == 1000 and "SCHQ" not in e.open)
e.today = date(2027, 2, 18); e.done = set(); e.tom_exits(15 * 60 + 50)
check("covered on 18 Feb", "SPTL" not in e.open)
fresh(date(2027, 1, 11))
check("catch-up on 11 Jan when 6 Jan was missed", e.open.get("SPTL", {}).get("side") == -1)
fresh(date(2027, 1, 11), {"open_daily": {}, "days": {}, "auct_last": {"auct": "2027-01-13"}})
check("no catch-up if this auction was already traded", "SPTL" not in e.open)
fresh(date(2027, 1, 5))
check("no entry outside the window", "SPTL" not in e.open)
fresh(date(2027, 1, 5))
e.today = date(2027, 1, 6); e.open = {"SPTL": dict(sid="x", side=1, qty=1, daily=True)}; e.done = set(); e.s_auct(st, 15 * 60 + 50, st["p"])
check("SPTL busy -> fallback SCHQ", e.open.get("SCHQ", {}).get("side") == -1)
e.done = set(); e.open = {}; e.today = date(2027, 1, 6); e.ledger = {"open_daily": {}, "days": {}}
e.s_auct(st, 15 * 60 + 30, st["p"])
check("not before 15:50", not e.open)
# scorecard helper: approximate NYSE calendar + next windows
nd = auction_dates.nyse_days(date(2027, 1, 1), date(2027, 4, 10))
check("nyse_days: 1 Jan, 18 Jan, 15 Feb, Good Friday 26 Mar closed; Columbus-type days not removed", all(d not in nd for d in (date(2027, 1, 1), date(2027, 1, 18), date(2027, 2, 15), date(2027, 3, 26))) and date(2027, 1, 4) in nd)
tab = auction_dates.next_windows(date(2026, 12, 12), n=2)
check("next_windows: 13 Jan auction shorted on Wed 06 Jan", "| Wed 13 Jan 2027 | Wed 06 Jan | Wed 13 Jan |" in tab and tab.count("\n") == 3)
# TreasuryDirect upcoming parser + merge (a moved date replaces the tentative one)
rows = [{"securityTermYear": "29", "securityType": "Bond", "competitiveAuctionCloseDate": "2027-01-14T00:00:00"},
        {"securityTermYear": "19", "securityType": "Bond", "competitiveAuctionCloseDate": "2027-01-20T00:00:00"},
        {"securityTermYear": "30", "securityType": "TIPS", "competitiveAuctionCloseDate": "2027-02-18T00:00:00"},
        {"securityTermYear": "", "securityType": "Bill", "competitiveAuctionCloseDate": "2027-01-12T00:00:00"}]
check("parse_upcoming keeps 30y bond + TIPS only", auction_dates.parse_upcoming(rows) == ["2027-01-14", "2027-02-18"])
bf_live.DRY = False
auction_dates.upcoming_30y = lambda timeout=10: ["2027-01-14"]
e2 = bf_live.Engine.__new__(bf_live.Engine); e2.today = date(2027, 1, 4)
got = e2.auction_dates({"dates_file": "research/brute/auctions_30y.json"})
check("merge: 14 Jan (moved) replaces 13 Jan, others kept", date(2027, 1, 14) in got and date(2027, 1, 13) not in got and date(2027, 2, 11) in got)
auction_dates.upcoming_30y = lambda timeout=10: (_ for _ in ()).throw(RuntimeError("net down"))
e3 = bf_live.Engine.__new__(bf_live.Engine); e3.today = date(2027, 1, 4)
check("network error -> file dates still used", date(2027, 1, 13) in e3.auction_dates({}))
bf_live.DRY = True
# M7 yield-futures tickets (no orders): dates, DST-safe Berlin times, Feb auction windows merged
import yield_ticket
T = yield_ticket.tickets(date(2026, 12, 12), 8)
check("tickets: first = tme 28 Dec -> 31 Dec SELL/BUY", T[0] == ("tme", date(2026, 12, 28), date(2026, 12, 31), "SELL", "BUY"))
check("tickets: auct 6 -> 13 Jan BUY/SELL", ("auct", date(2027, 1, 6), date(2027, 1, 13), "BUY", "SELL") in T)
check("tickets: Feb bond + TIPS windows merged 4 -> 18 Feb", ("auct", date(2027, 2, 4), date(2027, 2, 18), "BUY", "SELL") in T)
check("Berlin time 21:50 normally, 20:50 in the US-only DST week (25 Mar 2027)", yield_ticket.berlin(date(2027, 1, 6)).endswith("21:50") and yield_ticket.berlin(date(2027, 3, 25)).endswith("20:50"))
check("report renders", "Micro 30-Year Yield" in yield_ticket.report(date(2026, 12, 12)))
import pandas as pd
ys = pd.Series({pd.Timestamp(d): 4.80 for d in pd.bdate_range("2026-12-14", "2027-01-20")})
ys[pd.Timestamp("2026-12-31")] = 4.70                       # yield falls 10 bp over the month-end window -> tme +100 - 3.7
ys[pd.Timestamp("2027-01-13")] = 4.85; ys[pd.Timestamp("2027-01-06")] = 4.80   # auct window +5 bp -> +50 - 3.7
sh = {k: p for k, o, c, p in yield_ticket.shadow(ys, "2026-12-14")}
check("shadow: tme window +96.3 USD, auct window +46.3 USD", sh.get("tme") == 96.3 and sh.get("auct") == 46.3)
print("ALL OK" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
