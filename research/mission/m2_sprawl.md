# M2 – Sprawl audit (12 Dec 2026, mission worker)

Facts used: Claude paper bot + Swing v3 workflows are `disabled_manually` since 7 Dec (Felix: "near useless").
TREND-A is shadow-only. The only live paper system is the BF engine (MRD + GLD TOM, 50k Alpaca paper).
Last 13 regime-agent eval event calls (25 Nov - 11 Dec): all NONE.

## Scheduled tasks (Claude sessions = the expensive part)

| Task | Runs | Serves | Label | Action |
|:--|:--|:--|:--|:--|
| Regime check (10:07 NY) | 5/wk | regime.json for the DISABLED Claude bot + eval event call (13x NONE in a row) | USELESS | pause (tried: blocked by permission guard -> Needs Felix) |
| Market watch + Claude paper trader (3x/day) | 15/wk | ideas for the DISABLED Claude bot (paper-tracked only), NQ virtual eval, HQ news desk, **and its 14:52 NY push of ideas/risk_x.json is the cron fallback that starts the BF engine** | MOSTLY USELESS, 1 critical side effect | keep until the BF fallback is replaced; then cut to 1x/day (14:52) |
| Evaluation worker (night 01:17) | 7/wk | HQ refresh, coach, research overlapping the mission | PARTLY useful | keep; research part overlaps this mission |
| Radar refresh + pre-open note | 5/wk | dashboards for Felix's manual MNQ eval | useful until eval ends ~19 Dec | pause after 19 Dec |
| Eval signals sync (17:06) | 5/wk | eval signal CSV for HQ | useful until ~19 Dec | pause after 19 Dec |
| Daily digest (18:52) | 7/wk | Felix's one daily summary | useful | keep |
| E-Mail-Check (23:13) | 7/wk | non-trading | n/a | keep |
| Trading Mission worker | 4/day | this mission | useful | keep |

Disabled already: 2 old eval-sync tasks, old regime task, old radar task.

## GitHub workflows (no Claude cost, only Actions minutes)

| Workflow | Label |
|:--|:--|
| BF live engine (paper) | CORE - keep |
| Bot tests | keep |
| HQ data, Trade ledger, Bot audit | keep (cheap, feeds HQ) |
| Eval signal (Top One), NQ paper log, Virtual eval forward | keep until ~19 Dec, then disable |
| Market alert (phone push every 30 min) | low value; candidate to disable |
| Claude paper bot, Swing v3 | already disabled |
| bruteforce, bf_port, diag, mover_diag, mover_long_bt, research_cd, research_intraday, earnings_honest | manual/one-off research; no schedule cost -> leave |

## Savings if Felix approves
Pause Regime agent: -5 sessions/week. Market watch 3x -> 1x: -10 sessions/week. After 19 Dec: radar + eval sync: -10 sessions/week.
