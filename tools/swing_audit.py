"""26 Nov 2026 - nightly: swing bot LIVE vs its own RULES simulated at the close (yfinance, no orders).
A big daily gap = execution bug (duplicate orders, wrong leg, missed run). Output logs/swing_audit.md + state/swing_audit.json.
Rules simulated: vol core (20% target, MA200 filter) + IBS<0.1 boost + X_swing gate (S>2 x0.5) + inverse leg
(S>1.5, below 20d avg, <1x, no boost). Not simulated: event-risk overlay (judgment) -> small gaps on those days are normal.
Needs logs/equity_daily.csv (tools/swing_ledger.py) and state/claude_daily.json."""
import os, json, warnings
import numpy as np, pandas as pd, yfinance as yf
warnings.filterwarnings("ignore")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAP_FLAG = 500


def dl(s):
    d = yf.download(s, period="3y", progress=False, auto_adjust=True)
    d.columns = [c[0] if isinstance(c, tuple) else c for c in d.columns]
    return d


def target(d, boost=1.0):
    r = d.Close.pct_change(); vol = r.rolling(20).std() * np.sqrt(252)
    core = (0.20 / vol).clip(upper=1.0).where(d.Close >= d.Close.rolling(200).mean(), 0.0)
    ibs = (d.Close - d.Low) / (d.High - d.Low); on, o = [], False
    for i in range(len(d)):
        if o and i > 0 and d.Close.iloc[i] > d.High.iloc[i - 1]: o = False
        elif not o and ibs.iloc[i] < 0.10: o = True
        on.append(o)
    return (core + boost * pd.Series(on, index=d.index).astype(float)).clip(upper=2.0)


def rules_returns(px, S):
    b = px["BIL"].Close.pct_change(); out = 0
    for s in ("QQQ", "SPY"):
        d = px[s]; t = target(d); r = d.Close.pct_change()
        boost_on = (t - target(d, boost=0.0)) > 0.5
        below20 = d.Close < d.Close.rolling(20).mean(); s_ = S.reindex(d.index)
        t = t.where(~(s_ > 2.0), t * 0.5)
        t = t.where(~((s_ > 1.5) & below20 & (t < 1.0) & (~boost_on)), t - 0.5)
        pos = t.shift(1); idle = (1 - pos.abs()).clip(lower=0); lev = (pos.abs() - 1).clip(lower=0)
        out = out + 0.5 * (pos * r + idle * b.reindex(d.index).fillna(0) - lev * 0.01 / 252
                           - t.diff().abs().shift(1).fillna(0) * 0.0003)
    out.index = out.index.strftime("%Y-%m-%d")
    return out


def main():
    px = {s: dl(s) for s in ("QQQ", "SPY", "BIL", "SMH", "^VXN")}
    q = px["QQQ"].Close; rq = q.pct_change()
    rel3 = (px["SMH"].Close.reindex(q.index).pct_change() - rq).rolling(3).sum()
    z = lambda x: (x - x.rolling(252, min_periods=61).mean()) / x.rolling(252, min_periods=61).std()
    S = pd.concat([z(px["^VXN"].Close.reindex(q.index)), z(-rel3), z(rq.abs())], axis=1).mean(axis=1)
    rr = rules_returns(px, S)
    eq = pd.read_csv(os.path.join(ROOT, "logs", "equity_daily.csv")); eq = eq[eq.equity > 0].set_index("date")
    cl = json.load(open(os.path.join(ROOT, "state", "claude_daily.json")))
    eq["swing"] = eq.pnl - [cl.get(d, 0.0) for d in eq.index]
    rows = []
    for d in eq.index:
        if d < "2026-11-03" or d not in rr.index:
            continue
        sleeve = 0.5 * eq.equity.shift(1).get(d, 100000) if d < "2026-11-23" else 0.7 * eq.equity.shift(1).get(d, 100000)
        rule = float(rr[d] * sleeve); live = float(eq.swing[d])
        rows.append(dict(day=d, live=round(live), rules=round(rule), gap=round(live - rule)))
    flags = [r for r in rows if abs(r["gap"]) >= GAP_FLAG]
    tot_l, tot_r = sum(r["live"] for r in rows), sum(r["rules"] for r in rows)
    md = "# Swing bot: live vs its own rules (PAPER)\n\n"
    md += f"Since 3 Nov: live **${tot_l:+,}**, rules **${tot_r:+,}**, gap **${tot_l - tot_r:+,}**\n\n| Day | Live | Rules | Gap |\n|---|---|---|---|\n"
    md += "\n".join(f"| {r['day']} | {r['live']:+,} | {r['rules']:+,} | {r['gap']:+,}{' ⚠️' if abs(r['gap']) >= GAP_FLAG else ''} |" for r in reversed(rows))
    md += f"\n\n⚠️ = gap ≥ ${GAP_FLAG} → check that day's swing run log for an execution bug (small gaps: event-risk overlay, fill prices).\n"
    open(os.path.join(ROOT, "logs", "swing_audit.md"), "w").write(md)
    last = rows[-1] if rows else None
    json.dump(dict(live=tot_l, rules=tot_r, gap=tot_l - tot_r, last_day=last, last_day_flag=bool(last and abs(last["gap"]) >= GAP_FLAG),
                   flagged_days=[r["day"] for r in flags]), open(os.path.join(ROOT, "state", "swing_audit.json"), "w"), indent=1)
    print(md)


if __name__ == "__main__":
    main()
