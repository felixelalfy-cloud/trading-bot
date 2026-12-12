| ucits   | from_      |   ucits_pct_yr |   us_in_eur_pct_yr |   gap_pct_yr |   monthly_corr |
|:--------|:-----------|---------------:|-------------------:|-------------:|---------------:|
| IS04.DE | 2021-12-01 |          -7.04 |              -7.39 |         0.35 |          0.977 |
| 4GLD.DE | 2021-12-01 |          16.8  |              16.55 |         0.25 |          0.973 |
| XEON.DE | 2021-12-01 |           2.23 |             nan    |       nan    |        nan     |

Verdict (12 Dec 2026, worker): option D's UCITS legs track their US proxies well over 5 years (in EUR): 20+yr Treasury (IS04 as stand-in
for SXRC, same index) +0.35%/yr vs TLT, monthly corr 0.977; Xetra-Gold 4GLD +0.25%/yr vs GLD, corr 0.973 (no TER drag: 4GLD is a
gold-backed note). XEON money market +2.2%/yr since Dec 2021. => The US-proxy backtests of option D are valid for the UCITS version.
Ticker note: SXRC = IE00BFM6TC58 (acc class; quoted e.g. on gettex/Munich per TradingView) - Felix should confirm the symbol in IBKR's search.
Sources: https://www.justetf.com/en-at/etf-profile.html?isin=IE00BFM6TC58 , https://in.tradingview.com/symbols/MUN-SXRC
