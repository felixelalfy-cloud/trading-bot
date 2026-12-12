"""Live EVAL SIGNAL for Felix's Top One 50K eval (23 Nov 2026). No orders are placed - it only tells Felix what to type in.
Rules = the ones tested in research/plan/sim5.py (last 49 days: both setups at ~$500 risk passed 24 of 34 21-day windows):
  ORB30   : high/low of QQQ 9:30-10:00 NY. First 5-min bar (10:00-11:55) that CLOSES outside -> trade that way.
            stop = middle of the range, target = 2x the stop distance. Skipped if the stop is < 5 NQ points.
  TREND11 : at 11:00 NY, last close above the day's open AND above VWAP -> buy, below both -> sell, mixed -> nothing.
            stop = 0.25 x average daily range (10 days), target = 3x the stop.
Signal from QQQ 5-min bars (yfinance, consolidated volume); distances are % moves converted to NQ points.
Sends each signal as a GitHub issue (GitHub e-mails/pushes it to Felix) and logs it to logs/eval_signal.md.
Usage: python tools/eval_signal.py            -> live loop until 11:35 NY
       python tools/eval_signal.py --replay N -> print the signals the rule would have sent on the last N days
"""
import os, sys, json, math, time, subprocess, datetime as dt
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd

NY = ZoneInfo("America/New_York")
RISK_USD, PT_USD, FEE, MAX_C = 600, 2.0, 2.4, 10   # 23 Nov: $600 passed 29/38 21-day windows vs 24/34 at $500 (sim5, 49 days)       # MNQ: $2/pt, ~$2.40 fees+slippage per contract round trip
MIN_PTS = 5
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(ROOT, "logs", "eval_signal.md")
STATE = os.path.join(ROOT, "state", "eval_signal.json")
LOOP_END = dt.time(11, 35)
# 12 Dec 2026 ENDGAME (Felix: "do more toward the eval"): the Elite Access window ends ~18 Dec (5 US trading days left).
# research/mission/eval_endgame.md: TOF334758 needs +$2,808 with $2,192 room; P(pass in 5 trades) ~7% at 1 MNQ,
# ~31% at 2, ~42% at 3 (best), ~38% at 4 - IF TREND1030's 10-yr edge holds (~30-35% with zero edge). TOF334757 ($138 room) ~0%.
# So for these 5 days only, TREND1030 is pushed as PLACE for acct 334758 at ~$1,200 risk (3 MNQ at a 200-pt stop, 4 at 125),
# shrunk to what fits above the fail line.
ENDGAME = dict(acct="TOF334758", start="2026-12-14", until="2026-12-18", risk_usd=1200.0, max_c=6, balance=50192.20, fail=48000.0,
               target=53000.0, buf=100.0)
ENDGAME_STATE = os.path.join(ROOT, "state", "eval_endgame.json")


def endgame_on(day):
    return ENDGAME["start"] <= str(day) <= ENDGAME["until"]


def eg_load():
    try:
        return json.load(open(ENDGAME_STATE))
    except Exception:
        return {"balance": ENDGAME["balance"], "trades": [], "status": "open"}


def eg_save(d):
    os.makedirs(os.path.dirname(ENDGAME_STATE), exist_ok=True)
    json.dump(d, open(ENDGAME_STATE, "w"), indent=1)


def eg_contracts(pts, balance):
    """~$1,200 risk (best in the endgame sim), max 6 MNQ, never more than fits a full stop above the fail line (+$100)."""
    per = pts * PT_USD + FEE
    room = balance - ENDGAME["fail"] - ENDGAME["buf"]
    return max(0, min(ENDGAME["max_c"], int(ENDGAME["risk_usd"] / per + 0.5), int(room // per)))


def eg_settle(d, bars=None, today=None):
    """Settle earlier ENDGAME signals on NQ 1-min bars (stop/target in order, else exit at 15:55 NY).
    Assumes Felix placed each pushed signal; he can correct state/eval_endgame.json 'balance' any time."""
    today = today or dt.datetime.now(NY).date()
    todo = [t for t in d["trades"] if not t.get("done") and t["date"] < str(today)]
    if not todo:
        return d
    if bars is None:
        bars = yf_bars("NQ=F", "7d", "1m")
    for t in todo:
        day = dt.date.fromisoformat(t["date"])
        g = bars[[i.date() == day for i in bars.index]].between_time(t.get("after", "10:31"), "15:55")
        if not len(g):
            continue
        b = 1 if t["side"] == "BUY" else -1
        stop, tgt = t["entry"] - b * t["pts"], t["entry"] + b * t["tgt"]
        exit_px, why = float(g.close.iloc[-1]), "close 15:55 NY"
        for _, r in g.iterrows():
            if (b > 0 and r.low <= stop) or (b < 0 and r.high >= stop):
                exit_px, why = stop, "stop"; break
            if (b > 0 and r.high >= tgt) or (b < 0 and r.low <= tgt):
                exit_px, why = tgt, "target"; break
        pnl = round((exit_px - t["entry"]) * b * PT_USD * t["n"] - FEE * t["n"], 2)
        t.update(done=True, exit=exit_px, why=why, pnl=pnl)
        d["balance"] = round(d["balance"] + pnl, 2)
    if d["balance"] >= ENDGAME["target"]:
        d["status"] = "PASSED (estimated)"
    elif d["balance"] <= ENDGAME["fail"]:
        d["status"] = "FAILED (estimated)"
    return d


def yf_bars(sym, period, interval):
    import yfinance as yf
    x = yf.download(sym, period=period, interval=interval, progress=False, auto_adjust=False, prepost=False)
    if hasattr(x.columns, "levels"):
        x.columns = [c[0] for c in x.columns]
    x.columns = [c.lower() for c in x.columns]
    if interval != "1d":
        x.index = x.index.tz_convert(NY)
    return x


def vwap(g):
    tp = (g.high + g.low + g.close) / 3
    v = g.volume.replace(0, np.nan).fillna(1)
    return (tp * v).cumsum() / v.cumsum()


def contracts(pts):
    per = pts * PT_USD + FEE
    n = int(RISK_USD // per)
    if n == 0 and per <= 750:      # one contract allowed up to $750 risk (sim5 used $500-750)
        n = 1
    return max(0, min(MAX_C, n))


def day_signals(g, rng_pct, now_t=None, prev_close=None):
    """g = one day's 5-min QQQ bars from 9:30 (only COMPLETED bars), rng_pct = 10-day average daily range in %.
    Returns signals that are already decided by now_t (None = whole day)."""
    out = []
    t = [ts.strftime("%H:%M") for ts in g.index]
    if len(g) < 6 or t[0] != "09:30":
        return out
    hi, lo = float(g.high.iloc[:6].max()), float(g.low.iloc[:6].min())
    mid = (hi + lo) / 2
    for i in range(6, len(g)):
        if t[i] >= "12:00":
            break
        c = float(g.close.iloc[i])
        if c > hi or c < lo:
            side = "BUY" if c > hi else "SELL"
            e = float(g.open.iloc[i + 1]) if i + 1 < len(g) else c
            stop_pct = abs(e - mid) / e
            out.append(dict(setup="ORB30", bar=t[i], side=side, stop_pct=stop_pct, tgt_r=2.0,
                            why=f"5-min close {c:.2f} {'above high' if side == 'BUY' else 'below low'} {hi if side == 'BUY' else lo:.2f} of 9:30-10:00" + gap_note(side, g, prev_close)))
            break
    if "10:25" in t:   # TREND1030: same rule at 10:30 NY (16:30 Berlin). NQ 1-min 2015-2025: +0.07R (2015-20), +0.16R (2021-25), n=2120
        k = t.index("10:25")
        gg = g.iloc[:k + 1]
        c, o, v = float(gg.close.iloc[-1]), float(gg.open.iloc[0]), float(vwap(gg).iloc[-1])
        side = "BUY" if (c > o and c > v) else ("SELL" if (c < o and c < v) else None)
        if side:
            out.append(dict(setup="TREND1030", bar="10:30", side=side, stop_pct=0.25 * rng_pct, tgt_r=3.0,
                            why=f"10:30: QQQ {c:.2f} {'above' if side == 'BUY' else 'below'} open {o:.2f} and VWAP {v:.2f}"
                                " | 10-year test: +0.10R/trade, wins 40%, eval pass ~30% at $600"))
        else:
            out.append(dict(setup="TREND1030", bar="10:30", side=None, why=f"mixed: QQQ {c:.2f}, open {o:.2f}, VWAP {v:.2f} -> no trade"))
    if "10:55" in t:
        k = t.index("10:55")
        gg = g.iloc[:k + 1]
        c, o, v = float(gg.close.iloc[-1]), float(gg.open.iloc[0]), float(vwap(gg).iloc[-1])
        side = "BUY" if (c > o and c > v) else ("SELL" if (c < o and c < v) else None)
        if side:
            out.append(dict(setup="TREND11", bar="11:00", side=side, stop_pct=0.25 * rng_pct, tgt_r=3.0,
                            why=f"11:00: QQQ {c:.2f} {'above' if side == 'BUY' else 'below'} open {o:.2f} and VWAP {v:.2f}"))
        else:
            out.append(dict(setup="TREND11", bar="11:00", side=None, why=f"mixed: QQQ {c:.2f}, open {o:.2f}, VWAP {v:.2f} -> no trade"))
    return out


def gap_note(side, g, prev_close):
    # 23 Nov: last 49 days ORB WITH the overnight gap +0.38R/trade (23), AGAINST it -0.12R (20). Filtering lowered the
    # 21-day pass rate (fewer trades), so it is shown as information, not used to skip.
    if not prev_close:
        return ""
    gp = float(g.open.iloc[0]) / prev_close - 1
    w = (gp > 0) == (side == "BUY")
    return f" | gap {gp:+.2%}: {'WITH the gap (stronger, +0.38R avg)' if w else 'AGAINST the gap (weaker, -0.12R avg)'}"


def to_order(s, nq):
    pts = round(s["stop_pct"] * nq / 0.25) * 0.25
    if pts < MIN_PTS:
        return None
    tgt = round(pts * s["tgt_r"] / 0.25) * 0.25
    n = contracts(pts)
    return dict(pts=pts, tgt=tgt, n=n, risk=round(n * (pts * PT_USD + FEE)), ticks=int(pts * 4), tgt_ticks=int(tgt * 4))


def text(s, o, nq, now):
    if s.get("side") is None:
        return f"EVAL SIGNAL {now:%H:%M} NY: {s['setup']} - NO TRADE today", s["why"]
    paper = "" if (s["setup"] in LIVE_SETUPS or s.get("endgame")) else "PAPER - do NOT place | "
    if s.get("endgame"):
        paper = "ENDGAME - PLACE on 758 | "
    ev = EVIDENCE.get(s["setup"], "UNPROVEN: no record")
    title = (f"{paper}{ev.split(':')[0]} | EVAL SIGNAL {now:%H:%M} NY ({now.astimezone(ZoneInfo('Europe/Berlin')):%H:%M} Berlin): "
             f"{s['side']} {o['n']} MNQ - stop {o['pts']:g} pts, target {o['tgt']:g} pts")
    acct = "eval-x758" if s["setup"] == "TREND1030" else "eval-x757"
    body = (f"**{s['side']} {o['n']} MNQ at market** (account {acct}, MNQZ6)\n\n"
            f"- Bracket: stop **{o['pts']:g} pts** ({o['ticks']} ticks), target **{o['tgt']:g} pts** ({o['tgt_ticks']} ticks)\n"
            f"- Risk ~${o['risk']}, reward ~${int(o['n'] * o['tgt'] * PT_USD)}\n"
            f"- Setup: {s['setup']} - {s['why']}\n- NQ ~{nq:,.0f} (delayed ~10 min, only used to size the points)\n\n"
            f"- **Evidence: {ev}.** This is NOT a recommendation. Treat it as a gamble with ~${o['risk']} at risk.\n\n"
            + ("- **Endgame (14-18 Dec):** if the trade is still open at 21:55 Berlin, click Exit at Mkt (the test closed at 15:55 NY).\n\n" if s.get("endgame") else "")
            + f"Skip it if you can't enter within ~5 min, or if huge news is breaking right now.")
    return title, body


def push(title, body, prio="high"):
    """Phone push via ntfy (free app, no Claude tokens). Topic in env NTFY_TOPIC."""
    topic = os.environ.get("NTFY_TOPIC")
    if not topic:
        return
    short = body.replace("**", "").split("\n\nSkip it")[0][:900]
    subprocess.run(["curl", "-s", "-m", "15", "-H", f"Title: {title[:200]}", "-H", f"Priority: {prio}",
                    "-H", "Tags: chart_with_upwards_trend", "-H", "Click: https://claude.ai/artifact/4YfrTBxwsAJfVjS9tQo8xu#signals", "-d", short, f"https://ntfy.sh/{topic}"],
                   check=False, capture_output=True)


def notify(title, body):
    tok = os.environ.get("GH_TOKEN")
    repo = os.environ.get("GITHUB_REPOSITORY")
    print(title, "\n", body, flush=True)
    if tok and repo and os.environ.get("DRY_RUN", "").lower() != "true":
        subprocess.run(["gh", "api", "--silent", f"repos/{repo}/issues", "-f", f"title={title}", "-f", f"body={body}"], check=False)
        push(title, body)
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a") as fh:
        fh.write(f"\n### {title}\n{body}\n")


LIVE_SETUPS = set()   # 1 Dec 2026: NO setup is proven live -> every signal is PAPER (log only). TREND1030 was live for
#   acc 334758 since 24 Nov: 4 live paper trades -$1,010, last 60 days -1.4R. Put a setup back here only after 20+ logged
#   paper trades with total R > 0 (judged in logs/live_scorecard.md). Felix 1 Dec: "don't present unproven signals as good".
# 1 Dec 2026: honest evidence line on EVERY signal (title + body), so a signal never reads like a recommendation.
EVIDENCE = {
    "TREND1030": "UNPROVEN: live 4 trades -$1,010, last 60d -1.4R; 10-yr backtest only +0.16R/trade",
    "TREND11":   "UNPROVEN: 10-yr backtest ~0R without a TREND-A day; no live record",
    "ORB30":     "UNPROVEN: 10-yr backtest -0.26R/trade; paper ORB 3 stops in a row since 20 Nov",
}
#   # 24 Nov: Felix chose option 1 (acc 334758 = TREND1030, acc 334757 = Claude event calls); ORB30/TREND11 only logged


def event_call(day):
    """Today's Claude event call (state/event_call.json on main, written ~10:10 NY). Returns 'BUY'/'SELL'/'NONE' or None."""
    tok, repo = os.environ.get("GH_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
    if not (tok and repo):
        return None
    r = subprocess.run(["gh", "api", f"repos/{repo}/contents/state/event_call.json", "-H", "Accept: application/vnd.github.raw"],
                       capture_output=True, text=True)
    try:
        d = json.loads(r.stdout)
        return d.get("side") if d.get("date") == str(day) else None
    except Exception:
        return None


def gh_sent(day):
    """Setups already messaged today, read from the GitHub issues (source of truth across overlapping runs)."""
    tok, repo = os.environ.get("GH_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
    if not (tok and repo):
        return set()
    r = subprocess.run(["gh", "api", f"repos/{repo}/issues?state=all&per_page=50&since={day}T00:00:00Z",
                        "--jq", ".[]|select(.title|test(\"EVAL SIGNAL\"))|(.title+\" \"+(.body//\"\"))"],
                       capture_output=True, text=True)
    return {k for k in ("ORB30", "TREND11", "TREND1030") if k in r.stdout}


def orb_open(g, orb):
    """True if today's ORB trade (side, entry, stop, target in QQQ prices) has not hit stop or target yet."""
    if not orb:
        return False
    after = g[[ts.strftime("%H:%M") > orb["bar"] for ts in g.index]]
    b = 1 if orb["side"] == "BUY" else -1
    for h, l in zip(after.high, after.low):
        if (b == 1 and (l <= orb["stop"] or h >= orb["tgt"])) or (b == -1 and (h >= orb["stop"] or l <= orb["tgt"])):
            return False
    return True


def ten_day_range():
    d = yf_bars("QQQ", "1mo", "1d")
    d = d[d.index.date < dt.datetime.now(NY).date()]
    return float(((d.high - d.low) / d.close).tail(10).mean())


def live():
    now = dt.datetime.now(NY)
    if now.weekday() >= 5:
        print("weekend"); return
    try:
        st = json.load(open(STATE))
    except Exception:
        st = {}
    if st.get("date") != str(now.date()):
        st = {"date": str(now.date()), "sent": []}
    if endgame_on(now.date()) or str(now.date()) > ENDGAME["until"]:
        try:
            eg_save(eg_settle(eg_load()))          # settle yesterday's endgame trade before today's signal
        except Exception as e:
            print("endgame settle failed:", e, flush=True)
    rng = ten_day_range()
    try:
        dd = yf_bars("QQQ", "10d", "1d"); prev_close = float(dd[dd.index.date < now.date()].close.iloc[-1])
    except Exception:
        prev_close = None
    start = dt.datetime.combine(now.date(), dt.time(10, 0, 30), NY)
    if (start - now).total_seconds() > 45 * 60:   # 10 Dec 2026: late/early cron fired at 00:12 NY and slept ~10h -> 2x140 Actions min wasted
        print(f"too early ({now:%H:%M} NY), not waiting until 10:00 NY - exit", flush=True)
        return
    if now < start:
        print(f"waiting {(start - now).seconds / 60:.1f} min for 10:00 NY", flush=True)
        time.sleep((start - now).total_seconds())
    while dt.datetime.now(NY).time() < LOOP_END:
        now = dt.datetime.now(NY)
        try:
            x = yf_bars("QQQ", "1d", "5m")
            g = x[[i.date() == now.date() for i in x.index]].between_time("09:30", "15:55")
            g = g[g.index + pd.Timedelta(minutes=5) <= now]          # only completed 5-min bars
            nq = float(yf_bars("NQ=F", "1d", "1m").close.iloc[-1])
            st["sent"] = sorted(set(st["sent"]) | gh_sent(now.date()))   # 23 Nov: 2 overlapping runs sent ORB+TREND twice
            for s in day_signals(g, rng, prev_close=prev_close):
                if s["setup"] in st["sent"]:
                    continue
                eg = s["setup"] == "TREND1030" and endgame_on(now.date())
                if s["setup"] not in LIVE_SETUPS and not eg:
                    print("logged only (not pushed):", s["setup"], s.get("side"), flush=True)
                    st["sent"].append(s["setup"]); continue
                if s["setup"] == "TREND1030" and s.get("side"):
                    ec = event_call(now.date())
                    if ec in ("BUY", "SELL") and ec != s["side"]:
                        s = dict(s, side=None, why=s["why"] + f" | Claude's event call today is {ec} -> rule skipped (option 1)")
                t_end = dt.datetime.combine(now.date(), dt.time.fromisoformat(s["bar"]), NY) + dt.timedelta(minutes=5)
                if s["setup"] == "ORB30" and now - t_end > dt.timedelta(minutes=10):
                    print("stale ORB, not sent:", s["bar"], flush=True)          # never send a breakout >10 min late
                    st["sent"].append("ORB30"); continue
                if s["setup"] == "TREND11" and s.get("side") and st.get("orb", {}).get("side") not in (None, s["side"]) \
                        and orb_open(g, st.get("orb")):
                    # 60-day test: TREND against a still-open ORB 0/2, and in Tradovate it would just close the ORB
                    s = dict(s, side=None, why=s["why"] + " | opposite to today's ORB which is still open -> keep the ORB, no TREND")
                o = to_order(s, nq) if s.get("side") else None
                if eg and o:
                    egd = eg_load()
                    if egd.get("status") != "open":
                        s = dict(s, side=None, why=s["why"] + f" | endgame over: {egd['status']}")
                    else:
                        o = dict(o, n=eg_contracts(o["pts"], egd["balance"]))
                        o["risk"] = round(o["n"] * (o["pts"] * PT_USD + FEE))
                        s = dict(s, endgame=True, why=s["why"] + f" | ENDGAME 758: est. balance ${egd['balance']:,.0f}, "
                                 f"{o['n']} MNQ fits above the $48,000 line")
                if s.get("side") and (o is None or o["n"] < 1):
                    s = dict(s, side=None, why=s["why"] + f" | stop too small/large to size -> skipped")
                if s["setup"] == "ORB30" and o:
                    e = float(g.close.iloc[-1]); b = 1 if s["side"] == "BUY" else -1
                    st["orb"] = dict(side=s["side"], bar=s["bar"], stop=e - b * s["stop_pct"] * e,
                                     tgt=e + b * s["stop_pct"] * e * s["tgt_r"])
                title, body = text(s, o, nq, now)
                notify(title, body)
                if s.get("endgame") and s.get("side") and o and o["n"] >= 1:
                    egd = eg_load()
                    egd["trades"].append(dict(date=str(now.date()), side=s["side"], entry=nq, pts=o["pts"], tgt=o["tgt"],
                                              n=o["n"], after=(now + dt.timedelta(minutes=1)).strftime("%H:%M")))
                    eg_save(egd)
                st["sent"].append(s["setup"])
                json.dump(st, open(STATE, "w"), indent=1)
        except Exception as e:
            print("loop error:", e, flush=True)
        try:   # free extra: 1-min market alerts while this job runs anyway (the 30-min cron covers the rest of the day)
            import market_alert
            market_alert.main()
        except Exception as e:
            print("alert error:", e, flush=True)
        time.sleep(60)
    print("done", st, flush=True)


def replay(n):
    x = yf_bars("QQQ", "60d", "5m").between_time("09:30", "15:55")
    d = yf_bars("QQQ", "6mo", "1d")
    nq = yf_bars("NQ=F", "60d", "1d")
    days = sorted({i.date() for i in x.index})[-n:]
    for day in days:
        g = x[[i.date() == day for i in x.index]]
        prior = d[d.index.date < day]
        rng = float(((prior.high - prior.low) / prior.close).tail(10).mean())
        p = float(nq[nq.index.date < day].close.iloc[-1])
        pc = float(prior.close.iloc[-1])
        for s in day_signals(g, rng, prev_close=pc):
            o = to_order(s, p) if s.get("side") else None
            print(day, s["setup"], s.get("side"), (f"{o['n']} MNQ stop {o['pts']} tgt {o['tgt']}" if o else "-"), "|", s["why"])


if __name__ == "__main__":
    if "--replay" in sys.argv:
        replay(int(sys.argv[sys.argv.index("--replay") + 1]))
    else:
        live()
