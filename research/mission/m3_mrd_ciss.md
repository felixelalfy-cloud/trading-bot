# MRD entries by CISS stress (17 Dec 2026, run M)

(RSI2 < 20 AND close > SMA200) on QQQ/SMH/XLK, next-day close-to-close return. Split entries by yesterday's CISS above / below its
trailing 252-day median. Halves 2000-12 / 2013-26, Welch t of (high - low). Same 'watch' family as VVIX / COR1M (m3_cboe_new.md).

| ciss   | sym   | period   |   n_hi |   hi_bp |   n_lo |   lo_bp |    t |
|:-------|:------|:---------|-------:|--------:|-------:|--------:|-----:|
| US     | QQQ   | 2000-12  |    529 |    31.1 |    594 |     9.2 | 1.65 |
| US     | QQQ   | 2013-26  |    536 |    31.8 |    562 |    15.1 | 1.82 |
| US     | SMH   | 2000-12  |    533 |    16.3 |    628 |     7.3 | 0.62 |
| US     | SMH   | 2013-26  |    550 |    42.8 |    626 |    23.2 | 1.48 |
| US     | XLK   | 2000-12  |    555 |    16.9 |    629 |     2.2 | 1.26 |
| US     | XLK   | 2013-26  |    528 |    34.2 |    573 |    15.4 | 1.82 |
| EA     | QQQ   | 2000-12  |    523 |    31.2 |    600 |     9.4 | 1.64 |
| EA     | QQQ   | 2013-26  |    468 |    34.4 |    630 |    15   | 2.01 |
| EA     | SMH   | 2000-12  |    519 |    25.9 |    642 |    -0.3 | 1.8  |
| EA     | SMH   | 2013-26  |    482 |    49.2 |    694 |    20.7 | 2.09 |
| EA     | XLK   | 2000-12  |    546 |    15   |    638 |     4.1 | 0.94 |
| EA     | XLK   | 2013-26  |    469 |    37.6 |    632 |    14.7 | 2.15 |
