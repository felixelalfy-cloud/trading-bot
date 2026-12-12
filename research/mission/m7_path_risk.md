# M7: daily path risk, yield-futures plan on ~1,150 USD (13 Dec 2026)

Days with a position: auct 25.0%, tme 14.4%, both at once 0.0% (max contracts open: 2)
Total 2006-26: +13001 USD, +625 USD/yr
Max account drawdown (fixed 1 contract, start 1,150): -830 USD = -72% of start; deepest on 2023-11-08
Worst rolling 12 months: -736 USD (-64%); best +2084; share of 12m periods < 0: 8%
Worst single day: -314 USD on 2020-03-06
Worst mark-to-market inside a trade: auct -574, tme -294 USD (final worst -294)
Trades whose worst point was < -150 USD: 6.8% (35 of 516)
Bootstrap 1-year (20k, resampled months): median +611, p5 -149, p1 -449 USD; P(loss > 25% of 1,150) = 2.5%, P(loss > 50%) = 0.46%, P(any loss) = 10%

Margin note: IBKR margin per Micro yield contract is roughly a few hundred USD (check the order preview); with at most the max contracts above open, 1,150 USD covers margin but a worst trade uses a large share of the buffer.

## Per period

- 2006-2012: +787 USD/yr, max DD -711 USD, daily Sharpe 1.34
- 2013-2019: +626 USD/yr, max DD -448 USD, daily Sharpe 1.43
- 2020-2026: +462 USD/yr, max DD -830 USD, daily Sharpe 0.75
