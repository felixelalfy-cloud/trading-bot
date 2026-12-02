# Claude bot audit (PAPER) - 2026-12-02

| Metric | Value |
|---|---|
| Trading days | 17 of 24 |
| Total P&L | -999.91 |
| Win rate | 0.471 |
| Avg win / avg loss | 178.67 / -269.92 |
| Profit factor | 0.59 |
| Sharpe / Sortino (ann.) | -2.28 / -2.69 |
| Calmar | -6.79 |
| Max drawdown $ | -1547.19 |
| t-stat | -0.7 |
| Total w/o best day / best 2 | -1562.41 / -1936.8 |
| Size after loss vs after win | 0.99 |

## Verdict
- Edge: t-stat -0.70 on 17 trading days -> NOT proven (needs |t| >= 2). At this mean/spread you'd need ~139 trading days.
- Profit factor 0.59 (loses money per $ risked overall).
- No martingale pattern (day after a loss is 1.0x the size of the day after a win).
- Worst drawdown -$1,547 (-5.16% of the $30,000 sleeve), longest time under water 19 days.
