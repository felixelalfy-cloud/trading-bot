# Paper engine forward scorecard (virtual 50k)

_Built by tools/bf_scorecard.py from the repo ledger + fill logs; benchmarks from yfinance. Start 2026-12-11._

Trading days: 1 (last 2026-12-11)

engine runs: 1 of 4 trading days recorded -> MISSED 3: 2026-12-14, 2026-12-15, 2026-12-16 (workflow off or late start; core shadow keeps the record)

| what         |   ret_pct |   max_dd_pct | sharpe   |   last |
|:-------------|----------:|-------------:|:---------|-------:|
| Paper engine |         0 |            0 |          |  50000 |

Sharpe needs months of data; under ~60 days it is noise. Judge the trade counts and per-trade P&L first.

## Closed trades by sleeve

None yet.

## Fill vs official close (the backtests trade AT the close)

No fills yet.

gross cap: no entry trimmed so far

## Open positions (ledger)

None.

## MRD live 15:50 decision vs end-of-day rule (bug / timing check)

Agreement 100% over 3 symbol-days (research: ~94% expected at 15:50).

| day        | sym   |   live_ibs |   eod_ibs |   live_rsi |   eod_rsi | live   | eod   | match   |
|:-----------|:------|-----------:|----------:|-----------:|----------:|:-------|:------|:--------|
| 2026-12-11 | QQQ   |       0.66 |      0.65 |         46 |        45 | no     | no    | True    |
| 2026-12-11 | SMH   |       0.82 |      0.82 |         56 |        56 | no     | no    | True    |
| 2026-12-11 | XLK   |       0.71 |      0.68 |         41 |        40 | no     | no    | True    |

## PEAD live gap (IEX first bar) vs official open gap (data check)

No PEAD gap decisions logged yet.

## IBKR option D shadow (no orders; the real-money candidate)

Option D shadow since 2026-12-14 (3 days): +0.04% (QQQ -0.25%), max DD -0.1%. Current weights: {'QQQ': 0.16, 'TLT': 0.0, 'GLD': 0.0, 'SHY': 0.84}

IBKR option D ticket (PREVIEW, signal at 2026-12-16; prices = last close; coming decision Thu 31 Dec US close -> place on Xetra Mon 04 Jan 2027)

| sym   |   target_w |   now_w |   price_eur |   target_sh |   now_sh | order   |   limit |
|:------|-----------:|--------:|------------:|------------:|---------:|:--------|--------:|
| LYMS  |      0.184 |       0 |     101.88  |           1 |        0 | BUY 1   |  102.19 |
| IS04  |      0     |       0 |       2.784 |           0 |        0 | -       |         |
| 4GLD  |      0     |       0 |     110.42  |           0 |        0 | -       |         |
| XEON  |      0.816 |       0 |     151.141 |           5 |        0 | BUY 5   |  151.59 |

Orders: 2 -> fees ~2.80 EUR (0.28% of 1,000 EUR). Invested after orders ~858 EUR, left in cash ~142 EUR (whole shares). Sell orders first, then buys. Limit orders, Xetra, DAY. Check IBKR's fee preview; nothing is placed by Claude.

Fractional version (needs IBKR 'Trade in Fractions' permission):

IBKR option D ticket (PREVIEW, signal at 2026-12-16; prices = last close; coming decision Thu 31 Dec US close -> place on Xetra Mon 04 Jan 2027)

| sym   |   target_w |   now_w |   price_eur |   target_sh |   now_sh | order     |   limit |
|:------|-----------:|--------:|------------:|------------:|---------:|:----------|--------:|
| XNAS  |      0.184 |       0 |      58.01  |       3.146 |        0 | BUY 3.146 |   58.18 |
| IS04  |      0     |       0 |       2.784 |       0     |        0 | -         |         |
| 4GLD  |      0     |       0 |     110.42  |       0     |        0 | -         |         |
| XEON  |      0.816 |       0 |     151.141 |       5.371 |        0 | BUY 5.371 |  151.59 |

Orders: 2 -> fees ~2.80 EUR (0.28% of 1,000 EUR). Invested after orders ~994 EUR, left in cash ~6 EUR (fractional shares, IBKR). Sell orders first, then buys. Limit orders, Xetra, DAY. Check IBKR's fee preview; nothing is placed by Claude.

## IBKR CFD engine shadow (M7 candidate from ~3k USD; research/mission/m7_cfd_engine.md)

CFD engine shadow (3,000 USD, M7 candidate, EOD, no orders): 2 days since 2026-12-14: +1.05% (= +31 USD), max DD 0.0%, QQQ +1.13%; legs {'mrd': '+1.05%', 'tme': '+0.00%', 'auct': '+0.00%'}; MRD+tme only +1.05% (max DD 0.0%); MRD autocorr-insured +1.05% (scale now x1.0). Yardstick: backtest Sharpe 0.77/1.20 (retail financing), ~+13-22%/yr, DD ~-17%.

## Watch-list shadow (near-miss research rules, frozen 12 Dec 2026; out-of-sample record)

Watch-list shadow (EOD, no orders; rules frozen 12 Dec 2026):
- ung_thu: no finished trade since 2026-12-14 yet (research: 2007-26 ~ +21..28 bp/trade after costs, hit ~54%, ~50 trades/yr)
- reit_me: no finished trade since 2026-12-14 yet (research: 2008-26 ~ +25 bp/month-end window (8.8-12 bp/day x 3) before costs)
- tip_me: no finished trade since 2026-12-14 yet (research: 2006-26 ~ +15..20 bp/window before costs)
- fomc_safe: no finished trade since 2026-12-14 yet (research: 2005-15 / 2016-26 ~ +13 / +27 bp per meeting after costs (t 1.0 / 2.5), 8 meetings/yr)
- gld_posthol: no finished trade since 2026-12-14 yet (research: 1995-2010 / 2011-26 ~ +51 / +18 bp per day before costs (t 2.3 / 1.7), ~9-10 days/yr)
- tlt_buyback: no finished trade since 2026-12-14 yet (research: 2024-26 ~ +11 bp per operation day before costs vs -0.6 other days (t 1.3, 77 ops), ~25-30 ops/yr)

- mrd_cor1m (MRD entry days by COR1M vs 1y median): high 1 days, +350.4 bp / low 0 days (research 2007-26: high +16..21 bp/day more beyond VIX; watch only)

- etp_pc (ETF-option put/call z > 1 -> QQQ next 20d): today z +0.14; 0 signal days since 2026-12-14 (none finished); research 2023-26 +10.3% vs +1.7%, 2020-22 none; watch only

## IBKR basket shadow (possible real-money MRD route from ~5k USD; research/mission/m7_mrd_basket.md)

IBKR basket shadow since 2026-12-14 (2 days): -1.20% , max DD 0.0%, 1 entries. Holding after last close: cash.

## Core shadow from end-of-day data (keeps the record when the engine misses days)

Core shadow (MRD + 0.5 ROT, EOD, no PEAD) since 2026-12-14 (2 days): +2.48% = +1,239 USD on 50k (QQQ +1.13%), max DD 0.0%. Holding after last close: cash

M4 band: 0.1 months, max DD 0.0% vs limit -12.5% -> OK (inside the band). Pass check mid-March 2027.

TME shadow (VGLT 0.5, last 3 trading days of each finished month, separate from the band): +0.00% = +0 USD on 50k over 0 month(s).

AUCT shadow (SPTL 0.5 short, days -4..0 of each 30y auction, separate from the band): +0.00% = +0 USD on 50k (0 active days).

## PEAD shadow from end-of-day data (same rules as the engine; entry at the close)

PEAD shadow (EOD, 346 names) since 2026-12-14: 1 reaction days seen, 0 trades (0 closed).

No-trade reaction days: ORCL 2026-12-15: gap +4.5% < 5%

## Engine shadow = core + PEAD shadows (what the whole paper engine would have made from EOD data)

Engine shadow since 2026-12-15 (2 days): +2.48% = +1,239 USD on 50k, max DD 0.0%.

## Calendar sleeves: planned trades in the next 30 trading days (engine date logic; MRD/PEAD are signal-driven)

- 2026-12-28 (Mon): tme BUY VGLT (sell 2026-12-31)
- 2026-12-31 (Thu): ROT month-end decision (TLT/IAU/cash); tme SELL VGLT
- 2027-01-06 (Wed): auct SHORT SPTL (30y auction 2027-01-13)
- 2027-01-13 (Wed): auct COVER SPTL (auction day)
- 2027-01-26 (Tue): tme BUY VGLT (sell 2027-01-29)
- 2027-01-29 (Fri): ROT month-end decision (TLT/IAU/cash); tme SELL VGLT

## PEAD: earnings in the next 8 days (both sleeves; holidays not removed from reaction days)

| release (NY) | sym | sleeve | reaction day |
|---|---|---|---|
| Thu 17 Dec 08:00 | ACN | peadw | Thu 17 Dec |
| Thu 17 Dec 08:00 | CTAS | peadw | Thu 17 Dec |
| Thu 17 Dec 08:00 | GIS | pead | Thu 17 Dec |
| Thu 17 Dec 08:00 | KMX | peadw | Thu 17 Dec |
| Thu 17 Dec 16:00 | MU | pead | Fri 18 Dec |
| Thu 17 Dec 16:00 | NKE | pead | Fri 18 Dec |
| Fri 18 Dec 08:00 | DRI | peadw | Fri 18 Dec |
| Tue 22 Dec 08:00 | PAYX | peadw | Tue 22 Dec |

## Treasury auction short (auct): next windows

| auction | short at 15:50 on | cover at 15:50 on |
|---|---|---|
| Wed 13 Jan 2027 | Wed 06 Jan | Wed 13 Jan |
| Thu 11 Feb 2027 | Thu 04 Feb | Thu 11 Feb |
| Thu 18 Feb 2027 | Wed 10 Feb | Thu 18 Feb |

auct date list: last known 30y auction 2027-04-13 (117 days ahead, 5 left) -> OK

bond regime: 5y yield -8 bp over 63 days (falling) -> tme/auct historically strongest (~-5 bp per month-end window)

MRD autocorr: QQQ lag-1 daily autocorrelation over 252 days -0.10 -> mean-reverting -> normal MRD conditions

macro regime: CPI y/y 3.7% (high), Fed balance sheet +0.0% over 13 weeks (flat) -> historical Sharpe MRD 0.55/0.64, ROT 0.58/0.46 (by CPI / by balance sheet); tme works in every regime (t <= -2.4); engine core Sharpe only 0.28 in this exact regime (CPI > 3% + flat balance sheet, ~2 yrs of days, month median +0.5%) -> weak months are normal here

## M7 candidate (NO orders): bond-calendar trades on Micro 30Y yield futures, next tickets

| trade | open (Berlin) | close (Berlin) | contract |
|---|---|---|---|
| month-end long bonds | SELL 1 @ market, Mon 28 Dec 21:50 | BUY 1 @ market, Thu 31 Dec 21:50 | CME 5-Year Yield (5YY), NEXT month (front expires on the exit day) |
| auction short | BUY 1 @ market, Wed 06 Jan 21:50 | SELL 1 @ market, Wed 13 Jan 21:50 | CME 30-Year Yield (30Y), front month |
| month-end long bonds | SELL 1 @ market, Tue 26 Jan 21:50 | BUY 1 @ market, Fri 29 Jan 21:50 | CME 5-Year Yield (5YY), NEXT month (front expires on the exit day) |
| auction short | BUY 1 @ market, Thu 04 Feb 21:50 | SELL 1 @ market, Thu 18 Feb 21:50 | CME 30-Year Yield (30Y), front month |

Specs (CME, checked 12 Dec 2026): yield futures 2YY/5YY/10Y/30Y, 10 USD per bp, tick 0.1 bp = 1 USD, cash-settled, 2 monthly contracts listed, last trade = last business day of the month (BrokerTec 15:00 ET fix). Check at IBKR first: futures permission, margin, fees. A 20 bp move = 200 USD per contract.

Yield-futures shadow (1 contract per trade, after 3.7 USD costs) since 2026-12-14: no finished window yet.

## MRD watch levels for the next session

| sym | data to | last close | RSI2 now | RSI2<20 if 15:50 price below | SMA200 | RSI path possible |
|---|---|---|---|---|---|---|
| QQQ | 2026-12-16 | 638.94 | 68 | 614.81 (-3.8%) | 686.53 | no (below SMA200: only the IBS path can buy) |
| SMH | 2026-12-16 | 432.29 | 77 | 386.27 (-10.6%) | 527.35 | no (below SMA200: only the IBS path can buy) |
| XLK | 2026-12-16 | 156.54 | 73 | 147.71 (-5.6%) | 172.92 | no (below SMA200: only the IBS path can buy) |

IBS path: buy also whenever the 15:50 price is in the bottom 30% of the day's high-low range (any trend).

## What the research expects

- mrd: unseen 2005-15: Sharpe 0.62, ~7%/yr, ~33% average exposure; 2016-26 fit: 23%/yr; per leg-trade (m1_mrd_trades.md): ~13 trades/month, hold ~1.6 days, win 60-69%, mean +0.2..0.5%, avg win +1.2..1.6% vs avg loss -1.2..-1.8% -> a month under 50% wins is normal noise
- pead: 107 names: +2.5..3.1% vs SPY per trade (40d); unseen names only ~+0.5..1% -> expect the low end; ~1-1.5 entries/month (2026 shadow: 18 in 11.5 months); size 10% strong (gap>=10% or beat>=10%), 5% weak; peadw (239 more names) strong only, shared 5 slots; 13 Dec point-in-time S&P membership check (pead_pit*.md): pead +0.4..1.6%/trade after survivorship, peadw ~0 since 2020; with later-removed S&P names added (pead_removed.md) PEAD is ~0 per trade since 2020 -> expect ~0..+1%/trade; drop peadw if flat after ~30 trades
- m4_rule: mid-March 2027: PASS if fill-vs-close slippage <= 5 bp, live = EOD rule >= 90%, drawdown inside the band (core shadow line); research/mission/m4_decision_rule.md. Caveat (m4_band_highvol.md): starting with QQQ 21d vol > 35% (as on 13 Dec 2026, ~41-48%), 32% of 3-month windows broke -12.5% (8% overall) while the median 3-month return stayed +4% -> a band break this winter is a review, not proof the edge is gone
- rot: TLT/IAU monthly momentum, 50%, ~2.4 switches/yr; alone Sharpe ~0.5-0.7, value = diversification
- tme: VGLT 50% for the last 3 trading days of each month (from 28 Dec 2026): ~+10 bp/day in the window, ~+1.5..2%/yr of the account, 22 of 24 years positive but 2026 back-check negative; judge per year, not per month; research/mission/m3_tlt_monthend*.md; 17 Dec fading check (m3_tme_decay.md): 2022-26 only +15 bp/window (t 0.85), 2026 first losing year since 2004 -> expect ~+15 bp/window; REVIEW if the first 6 paper windows (Dec 2026-May 2027) sum < 0 (happens by chance ~1 in 3 times; switch off only if 12 windows to Nov 2027 sum < 0); per window (m3_tme_windows.md): win 65-68% until 2021, 58% since 2022, median +23..36 bp
- auct: SHORT SPTL 50% from day -5 to the 30y auction day (from 6 Jan 2027), ~13 trades/yr: ~-6 bp/day for long bonds in the window vs ~+3 otherwise -> ~+0.5..1%/yr of the account, value = diversifier (Sharpe +0.05..0.17 next to core); research/mission/m3_auction_*.md; 17 Dec per-window check 2010-26 (m3_auct_recent.md): mean +20..31 bp/window in every era but median ~+5 bp and only ~50% of windows win (a few big windows carry it) -> judge on 12+ months, not on single windows
- yield_futures: M7 shadow, no orders: auct on 30Y + tme on 5YY yield futures, 1 contract each: 2006-26 ~+620 USD/yr, ~+25 USD per window on average, sd ~100 per window, 20/21 years up, worst year -236 (contract picked after looking -> expect less); judge after ~3 months of windows; daily path max DD -830 USD (Nov 2023), so 1 contract each needs ~3,300 USD, 5YY month-end alone ~2,600 (research/mission/m7_path_risk.md)
- engine: MRD + 0.5 ROT + PEAD (pead+peadw) + tme + auct 2005-26 backtest: 1 month p10 -3.2%, median +2.4%, p90 +8.5%, 72% of months up; Sharpe 1.17 / 1.67 / 1.54 (2005-12 / 13-19 / 20-26; 2016-26 MRD is fit period -> expect less); research/mission/m4_engine_auct.md; live-code replay 2023-26 (in-sample): 48.5%/yr uncapped, ~41%/yr with the 1.9x cap, Sharpe 1.57, DD -23% (m4_replay_pnl.md, m4_gross_cap.md); 13 Dec honest base WITHOUT PEAD (point-in-time PEAD ~0, m4_engine_pit.md): month p10 -2.3%, median +1.5%, p90 +6.3%, Sharpe 1.34/1.34/1.60
