# Dip effect by size / value (17 Dec 2026, run M)

(1927-2026; file in /tmp only). MRD RSI path (RSI2 < 20 AND > SMA200), next-day return minus own trailing-year mean, plus own lag-1
autocorr. Blocks 1927-62 / 1963-98 / 1999-2026. Guides the mega-cap basket route (M7): if only BIG portfolios work since 1999, fine.

| portfolio   | period    |    n |    bp |      t |   autocorr |
|:------------|:----------|-----:|------:|-------:|-----------:|
| SMALL LoBM  | 1927-62   | 1035 | -12.7 |  -3.05 |      0.164 |
| SMALL LoBM  | 1963-98   | 1076 | -31.7 | -10.45 |      0.313 |
| SMALL LoBM  | 1999-2026 |  771 |  -7.1 |  -1.33 |     -0.017 |
| ME1 BM2     | 1927-62   | 1103 | -20.2 |  -4.55 |      0.202 |
| ME1 BM2     | 1963-98   | 1225 | -29.2 | -13.7  |      0.351 |
| ME1 BM2     | 1999-2026 |  893 |  -0.9 |  -0.22 |     -0.07  |
| SMALL HiBM  | 1927-62   | 1057 | -21.5 |  -3.91 |      0.199 |
| SMALL HiBM  | 1963-98   | 1213 | -27.2 | -12.75 |      0.34  |
| SMALL HiBM  | 1999-2026 |  834 |  -3.4 |  -0.8  |     -0.05  |
| BIG LoBM    | 1927-62   | 1179 |  -9.6 |  -2.96 |      0.066 |
| BIG LoBM    | 1963-98   | 1249 | -15.7 |  -5.92 |      0.15  |
| BIG LoBM    | 1999-2026 |  841 |   8.8 |   2.29 |     -0.084 |
| ME2 BM2     | 1927-62   | 1175 |  -9.6 |  -2.56 |      0.084 |
| ME2 BM2     | 1963-98   | 1296 | -14.5 |  -6.51 |      0.161 |
| ME2 BM2     | 1999-2026 |  886 |  -1.5 |  -0.45 |     -0.073 |
| BIG HiBM    | 1927-62   | 1102 |  -7.7 |  -1.35 |      0.056 |
| BIG HiBM    | 1963-98   | 1316 | -13.7 |  -6.25 |      0.158 |
| BIG HiBM    | 1999-2026 |  812 |  -2.3 |  -0.57 |     -0.059 |
