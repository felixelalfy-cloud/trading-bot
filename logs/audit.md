# Claude bot audit (PAPER) - 2026-12-03

| Metric | Value |
|---|---|
| Trading days | 18 of 25 |
| Total P&L | -927.61 |
| Win rate | 0.444 |
| Avg win / avg loss | 178.67 / -235.7 |
| Profit factor | 0.61 |
| Sharpe / Sortino (ann.) | -2.08 / -2.46 |
| Calmar | -6.04 |
| Max drawdown $ | -1547.19 |
| t-stat | -0.65 |
| Total w/o best day / best 2 | -1490.11 / -1864.5 |
| Size after loss vs after win | 0.92 |

## Verdict
- Edge: t-stat -0.65 on 18 trading days -> NOT proven (needs |t| >= 2). At this mean/spread you'd need ~170 trading days.
- Profit factor 0.61 (loses money per $ risked overall).
- No martingale pattern (day after a loss is 0.9x the size of the day after a win).
- Worst drawdown -$1,547 (-5.16% of the $30,000 sleeve), longest time under water 20 days.
