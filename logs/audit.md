# Claude bot audit (PAPER) - 2026-12-02

| Metric | Value |
|---|---|
| Trading days | 17 of 24 |
| Total P&L | -902.1 |
| Win rate | 0.471 |
| Avg win / avg loss | 178.67 / -259.05 |
| Profit factor | 0.61 |
| Sharpe / Sortino (ann.) | -2.06 / -2.44 |
| Calmar | -6.12 |
| Max drawdown $ | -1547.19 |
| t-stat | -0.63 |
| Total w/o best day / best 2 | -1464.6 / -1838.99 |
| Size after loss vs after win | 1.05 |

## Verdict
- Edge: t-stat -0.63 on 17 trading days -> NOT proven (needs |t| >= 2). At this mean/spread you'd need ~170 trading days.
- Profit factor 0.61 (loses money per $ risked overall).
- No martingale pattern (day after a loss is 1.1x the size of the day after a win).
- Worst drawdown -$1,547 (-5.16% of the $30,000 sleeve), longest time under water 19 days.
