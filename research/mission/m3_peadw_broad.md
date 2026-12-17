# peadw + strong PEAD events on independent data (17 Dec 2026, run N)

17 Dec 2026 (worker, run N): follow-up of m3_pead_broad.md for the peadw sleeve (239 other large caps, STRONG events only) and the
strong events of both lists, same independent Nasdaq data and causal proxy. Also: strong events by move size (5-10% move with
surprise >= 10% vs move >= 10%), to see which part of 'strong' carries the edge.

| period   | group                     |    n |   net_excess_40d_pct |     t |
|:---------|:--------------------------|-----:|---------------------:|------:|
| 2011-18  | peadw list strong         |  416 |                 0.88 |  2.48 |
| 2011-18  | live list strong          |  563 |                 1.07 |  2.5  |
| 2011-18  | both lists strong         |  563 |                 1.07 |  2.5  |
| 2011-18  | both: move>=10%           |  195 |                 2.44 |  2.78 |
| 2011-18  | both: move 5-10% & sp>=10 |  368 |                 0.34 |  1.17 |
| 2011-18  | rest of market strong     | 1238 |                 0.58 |  0.2  |
| 2019-26  | peadw list strong         |  633 |                 0.26 |  0.08 |
| 2019-26  | live list strong          |  924 |                 0.7  |  0.49 |
| 2019-26  | both lists strong         |  924 |                 0.7  |  0.49 |
| 2019-26  | both: move>=10%           |  386 |                 1.72 |  0.62 |
| 2019-26  | both: move 5-10% & sp>=10 |  538 |                -0.03 | -0.45 |
| 2019-26  | rest of market strong     | 2566 |                -0.6  | -1.57 |
| 2022-26  | peadw list strong         |  421 |                -0.35 | -1.21 |
| 2022-26  | live list strong          |  624 |                 0.47 | -0.33 |
| 2022-26  | both lists strong         |  624 |                 0.47 | -0.33 |
| 2022-26  | both: move>=10%           |  272 |                 1.21 | -0.69 |
| 2022-26  | both: move 5-10% & sp>=10 |  352 |                -0.11 | -0.28 |
| 2022-26  | rest of market strong     | 1790 |                -0.65 | -1.78 |

NOTE: in m3_pead_broad.md "live list" = pead + peadw names (both are kind pead). Split:

| period   | group                        |   n |   net_excess_40d_pct |     t |
|:---------|:-----------------------------|----:|---------------------:|------:|
| 2011-18  | pead-only list strong        | 147 |                 1.62 |  2.11 |
| 2011-18  | pead-only list weak          | 122 |                 0.43 |  0.19 |
| 2011-18  | peadw list weak (not traded) | 281 |                 0.56 |  0.26 |
| 2019-26  | pead-only list strong        | 291 |                 1.67 |  0.79 |
| 2019-26  | pead-only list weak          | 174 |                -0.6  | -0.88 |
| 2019-26  | peadw list weak (not traded) | 393 |                -1.64 | -4.21 |
| 2022-26  | pead-only list strong        | 203 |                 2.17 |  0.85 |
| 2022-26  | pead-only list weak          | 120 |                -1.13 | -1.1  |
| 2022-26  | peadw list weak (not traded) | 268 |                -1.59 | -3.25 |

Verdict: peadw strong events ~0 since 2019 (+0.26%, t 0.1; 2022-26 -0.35%) -> matches the existing rule 'drop peadw if flat after ~30 paper
trades'. The edge that is left sits in big moves (>= 10%: +2.4 / +1.7 / +1.2%, t 2.8 / 0.6 / -0.7); moves 5-10% with a >= 10% beat ~0
since 2019. Strong 'rest of market' names negative since 2019. Possible next step (not done, needs forward data): strong = move >= 10% only.
