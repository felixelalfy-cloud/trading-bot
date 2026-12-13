# PEAD on stocks later REMOVED from the S&P 500, events while still members (13 Dec 2026, run G)

88 removed names with events inside their membership; 3663 events, 201 rule-fired. x40 % vs SPY after 0.10%. all = every event (baseline for these names).

| period | all events n | all x40 | fired n | fired x40 | fired - all | t_cl (fired) | strong n | strong x40 |
|---|---|---|---|---|---|---|---|---|
| 2004-2012 | 1605 | +0.35 | 78 | +2.26 | +1.91 | +2.19 | 58 | +2.62 |
| 2013-2019 | 1444 | -1.42 | 88 | -1.55 | -0.14 | -0.23 | 64 | -1.08 |
| 2020-2026 | 614 | -3.26 | 35 | -8.22 | -4.95 | -2.55 | 28 | -6.22 |

## Combined rough point-in-time view (run G)
Rule-fired member events, x40 per trade (% vs SPY): current members live107 / wide239 (pead_pit.md) + later-removed names (this file):
- 2004-12: (123 x 2.17 + 180 x 2.51 + 78 x 2.26) / 381 = **+2.35**
- 2013-19: (120 x 2.67 + 157 x 1.09 + 88 x -1.55) / 365 = **+0.97**
- 2020-26: (132 x 2.58 + 251 x -0.62 + 35 x -8.22) / 418 = **-0.25**
The current-member sample is biased up (survivors), the removed sample biased down (picked because they later fell out); mixed in rough proportion they say: PEAD in S&P 500 stocks was real before 2013 and is ~0 since 2020. Expect ~0 to +1% per trade from the paper PEAD sleeves, not +2..3%. Keep on paper as a forward test (cheap); do NOT move PEAD toward real money without clear forward proof.

## Caveat (run G, checked)
Removed names WITH yfinance data are mostly market-cap demotions (2020-25: 55 of 67 with data); most M&A removals (26 of 35 in 2020-25, 67 of 81 in 2013-19) are delisted and missing - those usually ended with a takeover premium. So the removed sample is biased DOWN more than a fair point-in-time set, and the combined -0.25% (2020-26) is too pessimistic. Fair value lies between the member-only current sample (+1.6%, pead_pit.md) and -0.25%: expect ~0..+1% per trade.
