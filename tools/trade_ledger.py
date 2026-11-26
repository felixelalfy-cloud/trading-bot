"""26 Nov 2026 - READ-ONLY: rebuild every Claude-bot trade (round trip) from Alpaca paper orders.
Output: logs/trades.csv (one row per symbol-day) + summary printed. Sends NO orders.
Exit type: target | stop (original stop) | trail (stop moved into profit/breakeven) | close (flatten/end of day/regime/kill)
"""
import os, re, csv, sys
from collections import defaultdict
from datetime import datetime, timedelta, time as dtime
from zoneinfo import ZoneInfo
from alpaca.trading.client import TradingClient
from alpaca.trading.requests import GetOrdersRequest
from alpaca.trading.enums import QueryOrderStatus

NY = ZoneInfo("America/New_York")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SWING = {"SPY", "QQQ", "SSO", "QLD", "BIL"}
CID = re.compile(r"^claude-(\d{8})-([a-z0-9]+)-s([\d.]+)(?:-t([\d.]+))?")


def fv(x):
    try:
        return float(x)
    except Exception:
        return 0.0


def reasons_from_logs():
    """idea id per day -> reason text, from 'PLACED ... (reason)' log lines."""
    out = {}
    d = os.path.join(ROOT, "logs")
    for fn in os.listdir(d):
        m = re.match(r"claude_(\d{4})-(\d\d)-(\d\d)\.md$", fn)
        if not m:
            continue
        day = "".join(m.groups())
        for line in open(os.path.join(d, fn), errors="ignore"):
            mm = re.search(r"\[([a-z0-9]+) [A-Z.]+\] PLACED .*?\((.*)\)\s*$", line)
            if mm:
                out[(day, mm.group(1))] = mm.group(2)[:120]
    return out


def main():
    tc = TradingClient(os.environ["ALPACA_KEY"], os.environ["ALPACA_SECRET"], paper=True)
    start = datetime(2026, 10, 29, tzinfo=NY)
    end = datetime.now(NY)
    orders = []
    d = start
    while d < end:
        nxt = d + timedelta(days=1)
        orders += tc.get_orders(GetOrdersRequest(status=QueryOrderStatus.CLOSED, after=d, until=nxt, limit=500, nested=True))
        d = nxt
    why = reasons_from_logs()
    # every filled leg of a non-swing symbol, grouped by NY day + symbol
    fills = defaultdict(list)
    plans = {}
    for o in orders:
        if o.symbol in SWING:
            continue
        for leg in [o] + list(o.legs or []):
            q = fv(leg.filled_qty)
            if q <= 0 or not leg.filled_at:
                continue
            day = leg.filled_at.astimezone(NY).strftime("%Y%m%d")
            typ = str(getattr(leg.order_type, "value", leg.order_type))
            fills[(day, leg.symbol)].append(dict(t=leg.filled_at, side=str(leg.side.value), q=q, px=fv(leg.filled_avg_price),
                                                 typ=typ, stop=fv(leg.stop_price), cid=o.client_order_id or ""))
        m = CID.match(o.client_order_id or "")
        if m and fv(o.filled_qty) > 0:
            plans[(m.group(1), o.symbol)] = dict(id=m.group(2), stop0=float(m.group(3)), tgt=float(m.group(4)) if m.group(4) else None)
    rows = []
    for (day, sym), fl in sorted(fills.items()):
        fl.sort(key=lambda x: x["t"])
        p = plans.get((day, sym))
        if not p:
            continue
        first = fl[0]
        long = first["side"] == "buy"
        entry_q = sum(x["q"] for x in fl if x["side"] == first["side"])
        entry_px = sum(x["q"] * x["px"] for x in fl if x["side"] == first["side"]) / entry_q
        cash = sum((x["q"] * x["px"]) * (1 if x["side"] == "sell" else -1) for x in fl)
        exits = [x for x in fl if x["side"] != first["side"]]
        exit_q = sum(x["q"] for x in exits)
        exit_px = (sum(x["q"] * x["px"] for x in exits) / exit_q) if exit_q else 0
        if not exits:
            kind = "open?"
        elif any("limit" == x["typ"] for x in exits):
            kind = "target"
        elif any("stop" in x["typ"] for x in exits):
            st = [x for x in exits if "stop" in x["typ"]][0]["stop"]
            moved = st and abs(st - p["stop0"]) > 0.005
            kind = "trail" if moved else "stop"
        else:
            kind = "close"
        risk = entry_q * abs(entry_px - p["stop0"]) or 1
        t_in = first["t"].astimezone(NY).strftime("%H:%M")
        t_out = exits[-1]["t"].astimezone(NY).strftime("%H:%M") if exits else ""
        # what the target would have paid (planned R)
        plan_r = (abs(p["tgt"] - entry_px) / abs(entry_px - p["stop0"])) if p["tgt"] and entry_px != p["stop0"] else None
        rows.append(dict(day=day, symbol=sym, id=p["id"], side="long" if long else "short", qty=entry_q,
                         entry=round(entry_px, 2), stop0=p["stop0"], target=p["tgt"], exit=round(exit_px, 2), exit_type=kind,
                         t_in=t_in, t_out=t_out, pnl=round(cash, 2), risk=round(risk, 2), R=round(cash / risk, 2),
                         plan_R=round(plan_r, 2) if plan_r else "", reason=why.get((day, p["id"]), "")))
    path = os.path.join(ROOT, "logs", "trades.csv")
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()) if rows else ["day"])
        w.writeheader(); w.writerows(rows)
    by = defaultdict(lambda: [0, 0.0, 0.0])
    for r in rows:
        b = by[r["exit_type"]]; b[0] += 1; b[1] += r["pnl"]; b[2] += r["R"]
    print(f"{len(rows)} trades, total ${sum(r['pnl'] for r in rows):,.2f}, total {sum(r['R'] for r in rows):+.2f}R")
    for k, (n, pnl, R) in sorted(by.items()):
        print(f"  {k:7s} n={n:3d}  ${pnl:9,.2f}  {R:+7.2f}R  avg {R / n:+.2f}R")


if __name__ == "__main__":
    main()
