# Claude bot audit (PAPER) - 2026-12-04

| Metric | Value |
|---|---|
| Trading days | 19 of 26 |
| Total P&L | -988.81 |
| Win rate | 0.421 |
| Avg win / avg loss | 178.67 / -219.83 |
| Profit factor | 0.59 |
| Sharpe / Sortino (ann.) | -2.18 / -2.57 |
| Calmar | -6.19 |
| Max drawdown $ | -1547.19 |
| t-stat | -0.7 |
| Total w/o best day / best 2 | -1551.31 / -1925.7 |
| Size after loss vs after win | 0.84 |

## Verdict
- Edge: t-stat -0.70 on 19 trading days -> NOT proven (needs |t| >= 2). At this mean/spread you'd need ~157 trading days.
- Profit factor 0.59 (loses money per $ risked overall).
- No martingale pattern (day after a loss is 0.8x the size of the day after a win).
- Worst drawdown -$1,547 (-5.16% of the $30,000 sleeve), longest time under water 21 days.
