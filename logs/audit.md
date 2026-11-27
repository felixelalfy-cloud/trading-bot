# Claude bot audit (PAPER) - 2026-11-27

| Metric | Value |
|---|---|
| Trading days | 15 of 21 |
| Total P&L | -950.91 |
| Win rate | 0.467 |
| Avg win / avg loss | 193.12 / -287.85 |
| Profit factor | 0.59 |
| Sharpe / Sortino (ann.) | -2.33 / -2.75 |
| Calmar | -7.38 |
| Max drawdown $ | -1547.19 |
| t-stat | -0.67 |
| Total w/o best day / best 2 | -1513.41 / -1887.8 |
| Size after loss vs after win | 0.94 |

## Verdict
- Edge: t-stat -0.67 on 15 trading days -> NOT proven (needs |t| >= 2). At this mean/spread you'd need ~135 trading days.
- Profit factor 0.59 (loses money per $ risked overall).
- No martingale pattern (day after a loss is 0.9x the size of the day after a win).
- Worst drawdown -$1,547 (-5.16% of the $30,000 sleeve), longest time under water 16 days.
