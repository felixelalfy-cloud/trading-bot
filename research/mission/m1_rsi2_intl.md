# MRD RSI path + autocorr regime, international (17 Dec 2026, run M)

Japan, 1990-2026, USD excess returns; data_kf/). Same signal as m1_rsi2_1927.py. Split signals by trailing 252d lag-1 autocorr < 0 vs >= 0.
If the regime story is right: signals pay when autocorr < 0, not when >= 0, in every market.

| market   | period    | subset   |   n |   sig_bp |   other_bp |     t |   mean_autocorr |
|:---------|:----------|:---------|----:|---------:|-----------:|------:|----------------:|
| Europe   | 1991-2007 | all      | 503 |      1.1 |        3.6 | -0.58 |           0.015 |
| Europe   | 1991-2007 | ac<0     | 321 |      4.3 |        3.6 |  0.15 |           0.015 |
| Europe   | 1991-2007 | ac>=0    | 182 |     -4.7 |        3.6 | -1.17 |           0.015 |
| Europe   | 2008-26   | all      | 505 |      5.6 |        1.6 |  0.81 |           0.035 |
| Europe   | 2008-26   | ac<0     | 111 |     -6.2 |        1.6 | -0.73 |           0.035 |
| Europe   | 2008-26   | ac>=0    | 394 |      8.9 |        1.6 |  1.38 |           0.035 |
| Japan    | 1991-2007 | all      | 334 |      2   |       -0.2 |  0.29 |           0.043 |
| Japan    | 1991-2007 | ac<0     |  98 |     -3.1 |       -0.2 | -0.23 |           0.043 |
| Japan    | 1991-2007 | ac>=0    | 224 |      4.8 |       -0.2 |  0.5  |           0.043 |
| Japan    | 2008-26   | all      | 466 |     25.9 |        0.1 |  4.04 |          -0.135 |
| Japan    | 2008-26   | ac<0     | 435 |     26.3 |        0.1 |  3.98 |          -0.135 |
| Japan    | 2008-26   | ac>=0    |  31 |     20.5 |        0.1 |  0.85 |          -0.135 |
| AsiaPac  | 1991-2007 | all      | 559 |     -8.5 |        6.1 | -3.09 |           0.116 |
| AsiaPac  | 1991-2007 | ac<0     |  83 |      1.6 |        6.1 | -0.55 |           0.116 |
| AsiaPac  | 1991-2007 | ac>=0    | 460 |     -9.8 |        6.1 | -2.94 |           0.116 |
| AsiaPac  | 2008-26   | all      | 567 |    -10.2 |        3.2 | -3.35 |           0.128 |
| AsiaPac  | 2008-26   | ac<0     |  19 |     13.8 |        3.2 |  0.64 |           0.128 |
| AsiaPac  | 2008-26   | ac>=0    | 548 |    -11   |        3.2 | -3.5  |           0.128 |
