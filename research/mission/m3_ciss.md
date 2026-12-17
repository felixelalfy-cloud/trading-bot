# ECB CISS stress switch (17 Dec 2026, run M)

data-api.ecb.europa.eu). Pre-registered switch: hold the index ETF unless (CISS > its trailing 756-day 80th percentile AND CISS above
its value 21 days ago), using yesterday's CISS (1-day lag); out = cash at 0. 0.03%/side per switch. EA CISS -> EZU, SPY; US CISS -> SPY, QQQ.
Halves 2001-13 / 2014-26 (EZU from 2001). Pass = Sharpe gain >= +0.10 in both halves AND max DD not worse.
Caveat: CISS uses recursive normalization; small revision risk -> a pass would need a real-time check.

| ciss   | etf   | period   |   bh_sharpe |   sw_sharpe |   bh_dd |   sw_dd |   bh_cagr |   sw_cagr |   out_pct |
|:-------|:------|:---------|------------:|------------:|--------:|--------:|----------:|----------:|----------:|
| EA     | EZU   | 2001-13  |        0.26 |        0.29 |   -65.3 |   -61.1 |       3.5 |       4   |        12 |
| EA     | EZU   | 2014-26  |        0.38 |        0.56 |   -41.4 |   -27.4 |       5.8 |       8   |        12 |
| EA     | SPY   | 2001-13  |        0.32 |        0.38 |   -55.2 |   -52.3 |       4.6 |       5   |        12 |
| EA     | SPY   | 2014-26  |        0.78 |        0.96 |   -33.7 |   -18.8 |      12.6 |      13   |        12 |
| US     | SPY   | 2001-13  |        0.32 |        0.38 |   -55.2 |   -46.3 |       4.6 |       4.8 |        15 |
| US     | SPY   | 2014-26  |        0.78 |        0.8  |   -33.7 |   -28.6 |      12.6 |      10.2 |        14 |
| US     | QQQ   | 2001-13  |        0.27 |        0.25 |   -70.4 |   -73.3 |       3.8 |       3.2 |        15 |
| US     | QQQ   | 2014-26  |        0.85 |        0.79 |   -35.1 |   -39.3 |      17.5 |      13   |        14 |

CISS now: EA 0.010 (16 Dec 2026), US 0.015
