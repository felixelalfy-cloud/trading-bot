cost 0.30%/side, 365-day years

| coin    | rule         | period        |   cagr |   sharpe |     t |    dd |
|:--------|:-------------|:--------------|-------:|---------:|------:|------:|
| BTC-USD | buy&hold     | train 2015-20 |  111.8 |     1.39 |  3.41 | -83.4 |
| BTC-USD | buy&hold     | TEST 2021-26  |    8.9 |     0.43 |  1.06 | -76.6 |
| BTC-USD | trend SMA20  | train 2015-20 |  111.9 |     1.72 |  4.23 | -42.4 |
| BTC-USD | trend SMA20  | TEST 2021-26  |   -0.5 |     0.17 |  0.42 | -69.8 |
| BTC-USD | trend SMA50  | train 2015-20 |  111.3 |     1.65 |  4.04 | -60.5 |
| BTC-USD | trend SMA50  | TEST 2021-26  |   29   |     0.85 |  2.07 | -59.2 |
| BTC-USD | trend SMA100 | train 2015-20 |   95.6 |     1.45 |  3.55 | -62.7 |
| BTC-USD | trend SMA100 | TEST 2021-26  |   24.6 |     0.75 |  1.84 | -40.1 |
| BTC-USD | trend SMA200 | train 2015-20 |  107.1 |     1.52 |  3.72 | -70.5 |
| BTC-USD | trend SMA200 | TEST 2021-26  |   13.3 |     0.51 |  1.24 | -65.7 |
| BTC-USD | MRD dip      | train 2015-20 |  -19.7 |    -0.55 | -1.35 | -80.4 |
| BTC-USD | MRD dip      | TEST 2021-26  |  -26.6 |    -1.09 | -2.65 | -85.1 |
| ETH-USD | buy&hold     | train 2015-20 |   30.3 |     0.77 |  1.36 | -94   |
| ETH-USD | buy&hold     | TEST 2021-26  |   12.3 |     0.53 |  1.3  | -79.4 |
| ETH-USD | trend SMA20  | train 2015-20 |   88   |     1.28 |  2.26 | -64   |
| ETH-USD | trend SMA20  | TEST 2021-26  |   16.3 |     0.54 |  1.33 | -54.3 |
| ETH-USD | trend SMA50  | train 2015-20 |   55.9 |     1.03 |  1.82 | -61.4 |
| ETH-USD | trend SMA50  | TEST 2021-26  |   36.4 |     0.85 |  2.07 | -59.4 |
| ETH-USD | trend SMA100 | train 2015-20 |   30.5 |     0.77 |  1.37 | -63.1 |
| ETH-USD | trend SMA100 | TEST 2021-26  |   17.8 |     0.57 |  1.4  | -75.3 |
| ETH-USD | trend SMA200 | train 2015-20 |   33.3 |     0.82 |  1.45 | -71.7 |
| ETH-USD | trend SMA200 | TEST 2021-26  |   35.4 |     0.82 |  2    | -60.4 |
| ETH-USD | MRD dip      | train 2015-20 |  -21   |    -0.38 | -0.68 | -73.2 |
| ETH-USD | MRD dip      | TEST 2021-26  |  -16.6 |    -0.44 | -1.07 | -74.2 |

BTC-USD: train pick trend SMA20; TEST: {'coin': 'BTC-USD', 'rule': 'trend SMA20', 'period': 'TEST 2021-26', 'cagr': -0.5, 'sharpe': 0.17, 't': 0.42, 'dd': -69.8} vs B&H {'coin': 'BTC-USD', 'rule': 'buy&hold', 'period': 'TEST 2021-26', 'cagr': 8.9, 'sharpe': 0.43, 't': 1.06, 'dd': -76.6}

ETH-USD: train pick trend SMA20; TEST: {'coin': 'ETH-USD', 'rule': 'trend SMA20', 'period': 'TEST 2021-26', 'cagr': 16.3, 'sharpe': 0.54, 't': 1.33, 'dd': -54.3} vs B&H {'coin': 'ETH-USD', 'rule': 'buy&hold', 'period': 'TEST 2021-26', 'cagr': 12.3, 'sharpe': 0.53, 't': 1.3, 'dd': -79.4}

BTC SMA50 per year %:
|         |   2014 |   2015 |   2016 |   2017 |   2018 |   2019 |   2020 |   2021 |   2022 |   2023 |   2024 |   2025 |   2026 |
|:--------|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|
| BTC-USD |     -5 |     59 |     86 |    566 |    -39 |     80 |    315 |    119 |    -51 |    133 |     68 |     -1 |     10 |

corr BTC-SMA50 daily vs QQQ (trading days): 0.10

## Verdict (12 Dec 2026, worker): FAIL by the preset rule
- Train 2015-20 picks SMA20 for both coins; on unseen 2021-26 it gives BTC Sharpe 0.17 (B&H 0.43), ETH 0.54 (B&H 0.53). Fail.
- Dip rule (MRD) on crypto: strongly negative in both periods (BTC test Sharpe -1.09). Crypto is a momentum asset; never run MRD on it.
- SMA50 would pass on both coins in 2021-26 (Sharpe 0.85, t 2.07) but it was not the train pick -> hindsight; DD still -59%. Not added.
- Low corr with QQQ (0.10) would be useful, but the edge is not proven. Path closed for now.
