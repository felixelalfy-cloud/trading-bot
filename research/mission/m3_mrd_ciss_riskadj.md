# MRD entries by CISS stress, RISK-ADJUSTED (next-day return / 21d vol; hi_bp = 1e-4 vol units)

(RSI2 < 20 AND close > SMA200) on QQQ/SMH/XLK, next-day close-to-close return. Split entries by yesterday's CISS above / below its
trailing 252-day median. Halves 2000-12 / 2013-26, Welch t of (high - low). Same 'watch' family as VVIX / COR1M (m3_cboe_new.md).

| ciss   | sym   | period   |   n_hi |   hi_bp |   n_lo |   lo_bp |     t |
|:-------|:------|:---------|-------:|--------:|-------:|--------:|------:|
| US     | QQQ   | 2000-12  |    529 |  1417.9 |    594 |   830.7 |  0.89 |
| US     | QQQ   | 2013-26  |    536 |  2046.2 |    562 |  1821.1 |  0.3  |
| US     | SMH   | 2000-12  |    525 |   480.6 |    628 |   520.3 | -0.06 |
| US     | SMH   | 2013-26  |    550 |  1834.9 |    626 |  1473.7 |  0.51 |
| US     | XLK   | 2000-12  |    555 |  1014.7 |    629 |   361.6 |  1.02 |
| US     | XLK   | 2013-26  |    528 |  1970.3 |    573 |  1684.8 |  0.38 |
| EA     | QQQ   | 2000-12  |    523 |  1450.2 |    600 |   808.5 |  0.98 |
| EA     | QQQ   | 2013-26  |    468 |  2165.2 |    630 |  1757   |  0.55 |
| EA     | SMH   | 2000-12  |    511 |  1017.9 |    642 |    91.8 |  1.5  |
| EA     | SMH   | 2013-26  |    482 |  2026.1 |    694 |  1376.3 |  0.9  |
| EA     | XLK   | 2000-12  |    546 |   892.7 |    638 |   475.2 |  0.65 |
| EA     | XLK   | 2013-26  |    469 |  2038.8 |    632 |  1660.7 |  0.51 |
