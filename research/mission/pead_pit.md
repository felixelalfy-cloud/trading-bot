# PEAD with point-in-time S&P 500 membership (13 Dec 2026, run G)

Rule-fired events (gap>=5%, held, beat). member = event on/after the Wikipedia "Date added". x40 = 40d excess vs SPY (%); base = same stock any-day 40d excess in the same state and period; edge = x40 - base. Quarter-clustered t on edge.

| set | events | state | period | n | x40 | base | edge | t_cl |
|---|---|---|---|---|---|---|---|---|
| live107 | all fired | member | 04-12 | 123 | +2.17 | +1.74 | +0.43 | -0.03 |
| live107 | all fired | member | 13-19 | 120 | +2.67 | +1.74 | +0.93 | +1.53 |
| live107 | all fired | member | 20-26 | 132 | +2.58 | +1.03 | +1.55 | +1.12 |
| live107 | all fired | not yet | 04-12 | 45 | +5.81 | +5.83 | -0.02 | +0.25 |
| live107 | all fired | not yet | 13-19 | 14 | +8.03 | +6.40 | +1.62 | +0.48 |
| live107 | all fired | not yet | 20-26 | 1 | | | | |
| live107 | strong | member | 04-12 | 87 | +2.48 | +1.86 | +0.62 | -0.13 |
| live107 | strong | member | 13-19 | 65 | +3.49 | +2.08 | +1.41 | +1.23 |
| live107 | strong | member | 20-26 | 92 | +3.00 | +1.00 | +2.00 | +0.93 |
| live107 | strong | not yet | 04-12 | 43 | +5.92 | +5.88 | +0.04 | +0.30 |
| live107 | strong | not yet | 13-19 | 12 | +9.73 | +6.32 | +3.41 | +0.60 |
| live107 | strong | not yet | 20-26 | 1 | | | | |
| wide239 | all fired | member | 04-12 | 180 | +2.51 | +1.34 | +1.17 | +1.90 |
| wide239 | all fired | member | 13-19 | 157 | +1.09 | +0.81 | +0.28 | +0.47 |
| wide239 | all fired | member | 20-26 | 251 | -0.62 | +0.45 | -1.07 | -1.43 |
| wide239 | all fired | not yet | 04-12 | 183 | +2.83 | +3.35 | -0.52 | +0.56 |
| wide239 | all fired | not yet | 13-19 | 77 | +1.76 | +3.26 | -1.50 | -1.00 |
| wide239 | all fired | not yet | 20-26 | 48 | +4.88 | +4.57 | +0.30 | -0.31 |
| wide239 | strong | member | 04-12 | 125 | +2.52 | +1.44 | +1.08 | +1.46 |
| wide239 | strong | member | 13-19 | 86 | +2.30 | +1.01 | +1.29 | +1.01 |
| wide239 | strong | member | 20-26 | 150 | -0.45 | +0.55 | -1.00 | -1.21 |
| wide239 | strong | not yet | 04-12 | 124 | +2.80 | +3.59 | -0.79 | +0.98 |
| wide239 | strong | not yet | 13-19 | 64 | +2.36 | +3.29 | -0.93 | -0.30 |
| wide239 | strong | not yet | 20-26 | 42 | +6.25 | +4.90 | +1.35 | +0.17 |

## Verdict (run G)
- live 107 (pead): events while already an S&P 500 member keep a positive edge after their own baseline in all 3 periods (+0.4 / +0.9 / +1.6 %, strong +0.6 / +1.4 / +2.0), but t_cl <= 1.5 - smaller than the +2.3..3.9 of pead_surv.md. Keep, lower expectation.
- wide 239 (peadw, strong only): member events +1.1 / +1.3 / -1.0 % (t 1.5 / 1.0 / -1.2). The 2020-26 plus of earlier tests came from 'not yet member' events (+6.3% raw, = stocks that later joined the index after strong runs = survivorship). Point-in-time, peadw has NO edge since 2020. Keep on paper only as a forward test with expectation ~0; drop it if the scorecard shows nothing after ~30 trades.
