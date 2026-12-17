# Option D for a EUR investor (17 Dec 2026, run I)

Option D for a EUR investor (17 Dec 2026, run I). Felix's account is in EUR and the UCITS legs (XNAS, IS04, 4GLD) are unhedged, so
his returns = USD asset returns x EUR/USD, and his cash leg is a EUR money-market fund (XEON), not SHY.
Variants (all measured in EUR, 1,000 EUR, 1.40 EUR/ticket):
  live   = signals from USD prices (as optd_ticket does with US proxies), returns in EUR
  eurSig = signals (vol, 126d momentum) from EUR-converted prices
Cash leg in EUR = XEON.DE (from 2007; before that 0). Periods 2008-15 / 2016-26. Also the plain USD view for reference.
Question: does the frozen USD rule still hold for a EUR investor, and should signals use EUR prices? Pass for a change = +0.05 Sharpe both.

Sharpe / CAGR / maxDD

| variant | 2008-15 | 2016-26 |
|---|---|---|
| live: USD signals, EUR returns | 0.83 / 11.7% / -14% | 0.81 / 9.6% / -16% |
| EUR signals, EUR returns | 0.79 / 10.5% / -17% | 0.79 / 9.1% / -16% |
| reference: USD investor (SHY cash) | 0.90 / 8.6% / -12% | 0.85 / 9.3% / -18% |
| buy & hold Nasdaq in EUR | 0.69 / 15.4% / -41% | 0.83 / 18.3% / -31% |
