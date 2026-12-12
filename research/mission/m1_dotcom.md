  df = pd.concat(legs, axis=1)
  df = pd.concat(legs, axis=1)
| name           | period        |   cagr |   sharpe |   maxdd |     t |
|:---------------|:--------------|-------:|---------:|--------:|------:|
| MRD cost 0.03% | 2000-02 crash |   -3.4 |     0.04 |   -35.7 |  0.06 |
| MRD cost 0.03% | 2003-04       |   21.3 |     1.52 |    -9.9 |  2.15 |
| MRD cost 0.03% | 2000-04       |    5.9 |     0.35 |   -35.7 |  0.79 |
| MRD cost 0.06% | 2000-02 crash |   -6.9 |    -0.09 |   -40.8 | -0.15 |
| MRD cost 0.06% | 2003-04       |   17.2 |     1.26 |   -10.9 |  1.78 |
| MRD cost 0.06% | 2000-04       |    2.1 |     0.21 |   -40.8 |  0.46 |
| QQQ buy & hold | 2000-02 crash |  -35.8 |    -0.6  |   -83   | -1.03 |
| QQQ buy & hold | 2003-04       |   28.6 |     1.29 |   -15.9 |  1.82 |
| QQQ buy & hold | 2000-04       |  -15.1 |    -0.18 |   -83   | -0.39 |

per year % (0.06%):
|    |   2000 |   2001 |   2002 |   2003 |   2004 |
|---:|-------:|-------:|-------:|-------:|-------:|
|  0 |   -4.8 |   10.3 |  -23.1 |   37.5 |   -0.1 |

Verdict (12 Dec 2026, worker): RISK WARNING, rule unchanged. In the 2000-02 dot-com crash (never tested before) MRD made ~0
(Sharpe 0.04, -3.4%/yr) with a max drawdown of -36% (-41% at 0.06%/side); 2002 alone -23%. QQQ fell -83%, so MRD still protected a lot,
but the "-19% max DD" from 2005-26 is NOT a worst case: in a long grinding bear, dip buys keep failing. 2003-04 recovery: Sharpe 1.5.
Implication: budget a ~-35..-40% drawdown for MRD alone in a 2000-style bear (ROT/bonds would have helped then: TLT rose 2000-02).
Now (Dec 2026) Nasdaq is below its SMA200 -> watch the forward test DD; kill-switch idea for M7: stop MRD if paper DD < -25%.
