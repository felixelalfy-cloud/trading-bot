# PEAD third sample: 47 high-vol names never used for the rule (12 Dec 2026 pm, worker)

Names with earnings data: 47. Events 2010-26 (yfinance history).

| events   |   n |   names | first      |   x40 |   baseline |   edge |   median |   clustered_t |
|:---------|----:|--------:|:-----------|------:|-----------:|-------:|---------:|--------------:|
| all      | 211 |      43 | 2010-01-27 |  2.41 |       2.99 |  -0.58 |    -3.47 |          0.11 |
| strong   | 191 |      41 | 2010-01-27 |  2.81 |       2.99 |  -0.18 |    -4.1  |          0.41 |
| weak     |  20 |      12 | 2010-02-10 | -1.37 |       2.99 |  -4.35 |    -0.28 |         -0.85 |
## Verdict: NO edge in this third sample (caution, no change)
- 191 strong events on 41 high-volatility growth names (COIN, MSTR, IONQ, CVNA ...): +2.8% per 40d, but these names beat SPY by +3.0% on ANY 40 days (extreme survivorship), edge -0.2% (t 0.4), median -4.1%.
- The rule seems to work only on large, steadier companies (the 107 + 239 large caps). Keep peadw limited to large caps; do not add high-vol names. Small caveat for peadw: its edge (+0.8..1.1%) may also partly be survivorship we cannot remove.
