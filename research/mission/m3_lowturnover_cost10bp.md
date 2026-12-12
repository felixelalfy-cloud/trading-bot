# M3 low-turnover test (cost 0.10%/side, monthly)

Lookback picked on TRAIN by Sharpe, then frozen for TEST.

| name                    |   cagr |   sharpe |   maxdd |    t | period        |   trades/yr |
|:------------------------|-------:|---------:|--------:|-----:|:--------------|------------:|
| A QQQ>SMA L=6           |   10   |     0.72 |   -21.6 | 2.37 | TRAIN 2005-15 |         2   |
| A QQQ>SMA L=6           |   13.9 |     0.81 |   -28.6 | 2.68 | TEST 2016-26  |         1.7 |
| B dualmom top1 L=3      |   13.3 |     0.79 |   -29.2 | 2.62 | TRAIN 2005-15 |         4.5 |
| B dualmom top1 L=3      |   10.6 |     0.64 |   -19.3 | 2.12 | TEST 2016-26  |         5   |
| C top2 abs-mom L=3      |    8.7 |     0.69 |   -19.7 | 2.3  | TRAIN 2005-15 |         7   |
| C top2 abs-mom L=3      |    9.4 |     0.73 |   -18   | 2.41 | TEST 2016-26  |         6.9 |
| D volmanaged QQQ L=None |   10.9 |     0.76 |   -29.4 | 2.52 | TRAIN 2005-15 |         8.5 |
| D volmanaged QQQ L=None |   14.5 |     0.93 |   -22.8 | 3.09 | TEST 2016-26  |         9.3 |
| QQQ buy&hold            |   10.7 |     0.59 |   -53.4 | 1.95 | TRAIN 2005-15 |             |
| SPY buy&hold            |    7   |     0.44 |   -55.2 | 1.46 | TRAIN 2005-15 |             |
| QQQ buy&hold            |   18.1 |     0.85 |   -35.1 | 2.82 | TEST 2016-26  |             |
| SPY buy&hold            |   13.8 |     0.82 |   -33.7 | 2.7  | TEST 2016-26  |             |


## All train grid

| name                    |   cagr |   sharpe |   maxdd |    t | period   |
|:------------------------|-------:|---------:|--------:|-----:|:---------|
| A QQQ>SMA L=6           |   10   |     0.72 |   -21.6 | 2.37 | train    |
| A QQQ>SMA L=10          |    6.2 |     0.48 |   -26.2 | 1.58 | train    |
| A QQQ>SMA L=12          |    6.3 |     0.48 |   -27.1 | 1.58 | train    |
| B dualmom top1 L=3      |   13.3 |     0.79 |   -29.2 | 2.62 | train    |
| B dualmom top1 L=6      |    6.6 |     0.44 |   -25.9 | 1.45 | train    |
| B dualmom top1 L=12     |   10.5 |     0.62 |   -40.5 | 2.06 | train    |
| C top2 abs-mom L=3      |    8.7 |     0.69 |   -19.7 | 2.3  | train    |
| C top2 abs-mom L=6      |    8.3 |     0.66 |   -17.3 | 2.19 | train    |
| C top2 abs-mom L=12     |    6.9 |     0.56 |   -22.4 | 1.86 | train    |
| D volmanaged QQQ L=None |   10.9 |     0.76 |   -29.4 | 2.52 | train    |


## Per year %

|                  |   2005 |   2006 |   2007 |   2008 |   2009 |   2010 |   2011 |   2012 |   2013 |   2014 |   2015 |   2016 |   2017 |   2018 |   2019 |   2020 |   2021 |   2022 |   2023 |   2024 |   2025 |   2026 |
|:-----------------|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|
| A QQQ>SMA        |   -9.6 |    3.9 |   19   |  -12   |   51   |   11.6 |   -2.3 |   11.5 |   32.6 |   19.2 |    0.2 |   -3.1 |   32.7 |   10.7 |   23.9 |   28.9 |   27.4 |  -20.1 |   27.6 |   25.6 |    9.3 |    1.8 |
| B dualmom top1   |   16.9 |   31.1 |   24.4 |    1.9 |   21.1 |   18.1 |   11.5 |   -6.9 |   32.2 |   14.7 |   -9.8 |   -4.8 |   17.6 |    7   |    8.5 |   35.8 |    5.2 |  -14.4 |   25   |    4.3 |   38.7 |    4.9 |
| C top2 abs-mom   |    0.5 |   17.8 |    8.3 |    1.3 |   23.9 |   18.1 |   19.8 |   -3.6 |   19.1 |    9.8 |  -12.7 |   -4.9 |   19.7 |    4.3 |   10.3 |   15.8 |   11.1 |  -11.9 |   18.2 |   14.4 |   27.6 |    4.6 |
| D volmanaged QQQ |   -0.6 |    8.2 |   19   |  -21.3 |   32.4 |   17   |    4.6 |   16.2 |   35.4 |   15.7 |    4.5 |    5.1 |   32.1 |    4.7 |   27   |   17.9 |   21.1 |  -19.4 |   40.1 |   22.2 |   14.1 |    6.2 |
| QQQ B&H          |    1.6 |    7.1 |   19   |  -41.7 |   54.7 |   20.1 |    3.5 |   18.1 |   36.6 |   19.2 |    9.4 |    7.1 |   32.7 |   -0.1 |   39   |   48.4 |   27.4 |  -32.6 |   54.9 |   25.6 |   20.8 |    4.6 |


## Correlation with MRD daily returns (test 2016-26)

{'A QQQ>SMA': np.float64(0.49), 'B dualmom top1': np.float64(0.26), 'C top2 abs-mom': np.float64(0.31), 'D volmanaged QQQ': np.float64(0.61), 'QQQ B&H': np.float64(0.65)}

50/50 A QQQ>SMA + MRD TRAIN: {'name': '', 'cagr': np.float64(8.0), 'sharpe': np.float64(0.71), 'maxdd': np.float64(-15.7), 't': np.float64(2.37)}

50/50 A QQQ>SMA + MRD TEST: {'name': '', 'cagr': np.float64(17.9), 'sharpe': np.float64(1.18), 'maxdd': np.float64(-14.7), 't': np.float64(3.91)}

50/50 B dualmom top1 + MRD TRAIN: {'name': '', 'cagr': np.float64(9.9), 'sharpe': np.float64(0.87), 'maxdd': np.float64(-15.9), 't': np.float64(2.88)}

50/50 B dualmom top1 + MRD TEST: {'name': '', 'cagr': np.float64(16.4), 'sharpe': np.float64(1.17), 'maxdd': np.float64(-15.0), 't': np.float64(3.87)}

50/50 C top2 abs-mom + MRD TRAIN: {'name': '', 'cagr': np.float64(7.5), 'sharpe': np.float64(0.76), 'maxdd': np.float64(-15.5), 't': np.float64(2.53)}

50/50 C top2 abs-mom + MRD TEST: {'name': '', 'cagr': np.float64(15.6), 'sharpe': np.float64(1.25), 'maxdd': np.float64(-12.3), 't': np.float64(4.13)}

50/50 D volmanaged QQQ + MRD TRAIN: {'name': '', 'cagr': np.float64(8.4), 'sharpe': np.float64(0.71), 'maxdd': np.float64(-20.0), 't': np.float64(2.36)}

50/50 D volmanaged QQQ + MRD TEST: {'name': '', 'cagr': np.float64(18.1), 'sharpe': np.float64(1.22), 'maxdd': np.float64(-16.5), 't': np.float64(4.03)}
