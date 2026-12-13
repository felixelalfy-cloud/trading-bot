# Equal-weight quarterly rebalance window (13 Dec 2026)

Equal-weight quarterly rebalance (13 Dec 2026, worker): RSP (S&P 500 equal weight) rebalances to equal weights after the
close of the 3rd Friday of Mar/Jun/Sep/Dec (same day as the S&P quarterly rebalance). Flow buys the quarter's losers / sells
winners -> losers may rise into the rebalance and reverse after. ETF proxy: RSP minus SPY (equal weight minus cap weight) over
days -5..-1, day 0, +1..+5 around each rebalance Friday. Halves 2004-14 / 2015-26. Pass = same sign, |t| >= 2 in both.

| window   | period   |   n |   mean_bp |     t |
|:---------|:---------|----:|----------:|------:|
| -5..-1   | 2004-14  |  43 |      19.7 |  2.1  |
| -5..-1   | 2015-26  |  46 |     -24.5 | -1.8  |
| 0        | 2004-14  |  43 |       4.5 |  1.09 |
| 0        | 2015-26  |  46 |      -4.7 | -1.05 |
| +1..+5   | 2004-14  |  43 |     -10.3 | -1.03 |
| +1..+5   | 2015-26  |  46 |     -11.8 | -1.12 |
