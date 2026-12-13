# MRD signal breadth and slot sizing (13 Dec 2026)

MRD: does the next-day bounce depend on how many of QQQ/SMH/XLK signal the same day? (13 Dec 2026, worker)
If single-symbol signals are as good per unit as 3-symbol signals, a 'concentrate the free slots' sizing (weight 1/n_signals,
max 1.0 total) would use idle capital. Halves 2006-15 (MRD unseen) / 2016-26. Cost 3 bp/side.
Pass for a sizing change: variant Sharpe +0.05 in both halves vs live (1/3 per symbol).

Next-day return per signalling symbol:

| period   |   n_signals |   days |   mean_bp |    t |
|:---------|------------:|-------:|----------:|-----:|
| 2006-15  |           1 |    340 |      15.3 | 1.95 |
| 2006-15  |           2 |    264 |      13.1 | 1.93 |
| 2006-15  |           3 |    542 |      14.2 | 3.51 |
| 2016-26  |           1 |    304 |       4.4 | 0.43 |
| 2016-26  |           2 |    204 |      18.1 | 2.26 |
| 2016-26  |           3 |    645 |      38.6 | 8.24 |

Sizing variants (MRD alone):

| variant                  | period   |   cagr |   sharpe |   maxdd |   avg_gross |
|:-------------------------|:---------|-------:|---------:|--------:|------------:|
| live 1/3 each            | 2006-15  |    8.2 |     0.67 |   -15.8 |        0.33 |
| live 1/3 each            | 2016-26  |   23.5 |     1.37 |   -19.3 |        0.32 |
| 1/n (max 1.0 per symbol) | 2006-15  |   10.9 |     0.72 |   -16.2 |        0.46 |
| 1/n (max 1.0 per symbol) | 2016-26  |   23.5 |     1.19 |   -21.7 |        0.42 |
| max 0.5 per symbol       | 2006-15  |    9.4 |     0.69 |   -16.2 |        0.39 |
| max 0.5 per symbol       | 2016-26  |   24.2 |     1.32 |   -21.1 |        0.36 |
