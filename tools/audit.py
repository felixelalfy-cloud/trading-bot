"""26 Nov 2026 - Honest track-record audit of the Claude bot (PAPER).

Ideas taken from:
  - jesse-ai/jesse (jesse/services/metrics.py): Sharpe, Sortino, Calmar, max drawdown, underwater period
  - the "verify a trader before you copy him" idea: is the result luck (one big day)? is it statistically
    real (t-stat)? does size grow after losses (martingale / revenge sizing)?
    (concept only - that repo's code was malware and was NOT used)

Input : state/claude_daily.json   {"YYYY-MM-DD": pnl_usd, ...}
Output: state/audit.json + logs/audit.md
Run   : python tools/audit.py  [--capital 30000]
No network, no orders.
"""
import os, sys, json, math, statistics as st

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _sd(x):
    return st.stdev(x) if len(x) > 1 else 0.0


def audit(daily, capital=30000.0):
    days = sorted(daily)
    pnl = [float(daily[d]) for d in days]
    traded = [p for p in pnl if p != 0]
    out = {"days": len(pnl), "traded_days": len(traded), "capital": capital}
    if not traded:
        out["verdict"] = ["No trading days yet - nothing to audit."]
        return out

    total = sum(pnl)
    wins = [p for p in traded if p > 0]; losses = [p for p in traded if p < 0]
    gp, gl = sum(wins), -sum(losses)
    out.update(total=round(total, 2), mean_day=round(total / len(pnl), 2),
               win_rate=round(len(wins) / len(traded), 3),
               avg_win=round(gp / len(wins), 2) if wins else 0.0,
               avg_loss=round(-gl / len(losses), 2) if losses else 0.0,
               profit_factor=round(gp / gl, 2) if gl else None,
               best_day=round(max(pnl), 2), worst_day=round(min(pnl), 2))

    # returns on the sleeve capital (all calendar trading days, flat days count as 0)
    r = [p / capital for p in pnl]
    mu, sd = st.mean(r), _sd(r)
    down = [x for x in r if x < 0]
    dsd = math.sqrt(sum(x * x for x in down) / len(r)) if down else 0.0
    out["sharpe"] = round(mu / sd * math.sqrt(252), 2) if sd else None
    out["sortino"] = round(mu / dsd * math.sqrt(252), 2) if dsd else None

    # drawdown on the cumulative $ curve
    eq, peak, mdd, under, longest = 0.0, 0.0, 0.0, 0, 0
    for p in pnl:
        eq += p; peak = max(peak, eq); mdd = min(mdd, eq - peak)
        under = under + 1 if eq < peak else 0; longest = max(longest, under)
    out["max_drawdown"] = round(mdd, 2)
    out["max_drawdown_pct_capital"] = round(mdd / capital * 100, 2)
    out["longest_underwater_days"] = longest
    ann = mu * 252
    out["calmar"] = round(ann / abs(mdd / capital), 2) if mdd else None

    # significance: is the average day different from 0?
    tsd = _sd(traded)
    t = (st.mean(traded) / (tsd / math.sqrt(len(traded)))) if tsd else 0.0
    out["t_stat"] = round(t, 2)
    out["days_needed_for_t2"] = (math.ceil((2 * tsd / abs(st.mean(traded))) ** 2)
                                 if st.mean(traded) and tsd else None)

    # luck: result without the best days
    srt = sorted(pnl, reverse=True)
    out["total_without_best_day"] = round(total - srt[0], 2)
    out["total_without_best_2"] = round(total - sum(srt[:2]), 2)

    # martingale / revenge sizing: is the day after a loss bigger (in |$|) than the day after a win?
    after_loss = [abs(pnl[i + 1]) for i in range(len(pnl) - 1) if pnl[i] < 0 and pnl[i + 1] != 0]
    after_win = [abs(pnl[i + 1]) for i in range(len(pnl) - 1) if pnl[i] > 0 and pnl[i + 1] != 0]
    ratio = (st.mean(after_loss) / st.mean(after_win)) if after_loss and after_win and st.mean(after_win) else None
    out["size_after_loss_vs_after_win"] = round(ratio, 2) if ratio else None

    v = []
    v.append(f"Edge: t-stat {t:+.2f} on {len(traded)} trading days -> "
             + ("statistically real (|t| >= 2)." if abs(t) >= 2 else "NOT proven (needs |t| >= 2)."
                + (f" At this mean/spread you'd need ~{out['days_needed_for_t2']} trading days." if out["days_needed_for_t2"] else "")))
    if out["profit_factor"] is not None:
        v.append(f"Profit factor {out['profit_factor']} ({'loses money' if out['profit_factor'] < 1 else 'makes money'} per $ risked overall).")
    if total > 0 and out["total_without_best_day"] <= 0:
        v.append("LUCK FLAG: the whole profit comes from the single best day.")
    elif total > 0 and out["total_without_best_2"] <= 0:
        v.append("LUCK FLAG: the profit comes from the 2 best days.")
    if ratio and ratio >= 1.5:
        v.append(f"MARTINGALE FLAG: days after a loss are {ratio:.1f}x bigger than days after a win (sizing up to win it back).")
    elif ratio:
        v.append(f"No martingale pattern (day after a loss is {ratio:.1f}x the size of the day after a win).")
    v.append(f"Worst drawdown -${abs(mdd):,.0f} ({out['max_drawdown_pct_capital']}% of the ${capital:,.0f} sleeve), "
             f"longest time under water {longest} days.")
    out["verdict"] = v
    return out


def to_md(a, day=""):
    rows = [("Trading days", f"{a.get('traded_days')} of {a.get('days')}"), ("Total P&L", a.get("total")),
            ("Win rate", a.get("win_rate")), ("Avg win / avg loss", f"{a.get('avg_win')} / {a.get('avg_loss')}"),
            ("Profit factor", a.get("profit_factor")), ("Sharpe / Sortino (ann.)", f"{a.get('sharpe')} / {a.get('sortino')}"),
            ("Calmar", a.get("calmar")), ("Max drawdown $", a.get("max_drawdown")),
            ("t-stat", a.get("t_stat")), ("Total w/o best day / best 2", f"{a.get('total_without_best_day')} / {a.get('total_without_best_2')}"),
            ("Size after loss vs after win", a.get("size_after_loss_vs_after_win"))]
    md = f"# Claude bot audit (PAPER){(' - ' + day) if day else ''}\n\n| Metric | Value |\n|---|---|\n"
    md += "\n".join(f"| {k} | {v} |" for k, v in rows if "total" in a or k == "Trading days")
    md += "\n\n## Verdict\n" + "\n".join(f"- {x}" for x in a.get("verdict", [])) + "\n"
    return md


def main():
    cap = 30000.0
    if "--capital" in sys.argv:
        cap = float(sys.argv[sys.argv.index("--capital") + 1])
    daily = json.load(open(os.path.join(ROOT, "state", "claude_daily.json")))
    a = audit(daily, cap)
    last = max(daily) if daily else ""
    json.dump(dict(a, through=last), open(os.path.join(ROOT, "state", "audit.json"), "w"), indent=1)
    os.makedirs(os.path.join(ROOT, "logs"), exist_ok=True)
    open(os.path.join(ROOT, "logs", "audit.md"), "w").write(to_md(a, last))
    print(to_md(a, last))


if __name__ == "__main__":
    main()
