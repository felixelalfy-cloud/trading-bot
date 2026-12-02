# Claude bot audit (PAPER) - 2026-12-01

| Metric | Value |
|---|---|
| Trading days | 16 of 23 |
| Total P&L | -873.42 |
| Win rate | 0.5 |
| Avg win / avg loss | 178.67 / -287.85 |
| Profit factor | 0.62 |
| Sharpe / Sortino (ann.) | -2.04 / -2.42 |
| Calmar | -6.19 |
| Max drawdown $ | -1547.19 |
| t-stat | -0.61 |
| Total w/o best day / best 2 | -1435.92 / -1810.31 |
| Size after loss vs after win | 0.94 |

## Verdict
- Edge: t-stat -0.61 on 16 trading days -> NOT proven (needs |t| >= 2). At this mean/spread you'd need ~171 trading days.
- Profit factor 0.62 (loses money per $ risked overall).
- No martingale pattern (day after a loss is 0.9x the size of the day after a win).
- Worst drawdown -$1,547 (-5.16% of the $30,000 sleeve), longest time under water 18 days.
