# Option D: Nasdaq sizing by implied vol (VXN) vs 21d realized (17 Dec 2026, run H)

VXN target 0.190 chosen so the average Nasdaq weight in 2010-16 matches the live rule (0.406). 1,000 EUR account, 1.40 EUR/ticket.

| period | live CAGR | live Sharpe | live DD | VXN CAGR | VXN Sharpe | VXN DD | avg Nasdaq w live/VXN |
|---|---|---|---|---|---|---|---|
| 2010-2016 | 7.6% | 0.89 | -10.0% | 8.1% | 0.95 | -10.0% | 0.41/0.40 |
| 2017-2026 | 10.3% | 0.92 | -17.9% | 10.2% | 0.90 | -20.2% | 0.39/0.40 |
| 2020-2020 | 14.1% | 1.03 | -14.1% | 17.8% | 1.26 | -13.2% | 0.30/0.32 |
| 2022-2022 | -15.5% | -1.80 | -15.7% | -18.2% | -1.67 | -18.5% | 0.23/0.33 |
| 2025-2026 | 14.6% | 0.93 | -17.9% | 15.0% | 0.95 | -18.1% | 0.40/0.42 |

Verdict (unseen 2017-26): Sharpe 0.92 -> 0.90, DD -17.9% -> -20.2% -> FAIL (keep realized vol)
Today: VXN 30.5% vs 21d realized 40.9% -> Nasdaq weight live 0.18 vs VXN 0.31
