# Option D: broker cost comparison (1,000 EUR start, 2006-2026, proxies)

Fee schedules (web-checked 17 Dec 2026, justETF broker pages, retrieved Oct 2026; Felix must re-check before acting):
- IBKR (current account): Xetra ETF ~1.40 EUR per order all-in (0.05%, min 1.25 + venue fees, as in optd_ticket.py). The money
  market leg must be an ETF (XEON): IBKR pays no interest on the first 10k of cash -> every rebalance also trades XEON.
- Trade Republic: 1 EUR per order, fractions allowed, cash earns interest (2.25% at fetch time) -> money-market leg = plain cash,
  no XEON orders.
- Scalable FREE: 0.99 EUR per order; ETFs of partner issuers (Amundi, iShares, Vanguard, Xtrackers) free from 250 EUR order size;
  gold ETC (not a partner product) 0.99; cash earns interest -> no money-market orders.
Proxy returns (QQQ/TLT/GLD/SHY in USD; cash = SHY return for every broker, so only fees differ). Spread 0.05% on traded weight.

| broker        |   cagr_pct |   sharpe |   orders_per_yr |   fees_eur_per_yr |   fees_2026 |   end_eur |
|:--------------|-----------:|---------:|----------------:|------------------:|------------:|----------:|
| IBKR          |      10.7  |     0.99 |            10.2 |             14.6  |       24.46 |      9348 |
| TradeRepublic |      11.07 |     1.03 |             6.5 |              6.5  |        8    |     10099 |
| ScalableFREE  |      11.21 |     1.04 |             6.5 |              2.37 |        0.99 |     10405 |

## Fees per year (EUR)
|               |   2006 |   2007 |   2008 |   2009 |   2010 |   2011 |   2012 |   2013 |   2014 |   2015 |   2016 |   2017 |   2018 |   2019 |   2020 |   2021 |   2022 |   2023 |   2024 |   2025 |   2026 |
|:--------------|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|
| IBKR          |   8.4  |  22.4  |  14    |  14    |  14    |  11.2  |   8.4  |   8.4  |    2.8 |   12.6 |  25.2  |   8.4  |  19.6  |  19.6  |  25.2  |  21.49 |  14.18 |   8.65 |    8.4 |     14 |  24.46 |
| TradeRepublic |   4    |  11    |   5    |   8    |   7    |   5    |   6    |   3    |    1   |    5   |  13    |   5    |   7    |   9    |  13    |   9    |   6    |   3    |    3   |      5 |   8    |
| ScalableFREE  |   2.97 |   6.93 |   2.97 |   4.95 |   2.97 |   0.99 |   2.97 |   0.99 |    0   |    0   |   3.96 |   2.97 |   1.98 |   1.98 |   3.96 |   2.97 |   2.97 |   1.98 |    0   |      0 |   0.99 |

