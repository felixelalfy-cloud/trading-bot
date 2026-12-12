# Night worker notes (read first every run)

## 0. READ FIRST - changes 26-27 Nov 2026 (Felix asked for them; do not revert without 20+ new live trades of evidence)
- TREND-A is SHADOW-ONLY (PLAN_LIVE=False): live 4 trades -$1,010 = the whole Claude-bot loss; idea trades 27 trades +$396 (+5.1R).
- NEW MOVER rule (tools/mover_scan.py, tag [mover]): 4%+ movers on 2x volume, WITH the move, stop VWAP -/+ 0.2 ATR, 2R, slots 9:55/10:55/11:55/12:55 NY,
  max 6/day, 0.4% of equity risk, no X / streak brake / loser limit (regime size still applies). Backtest 156 stocks ~40d: +0.087R/trade, t=1.29,
  both halves +, fade -0.22R. Live scanner == backtest picks on 39/39 days. NOT proven: judge on live [mover] rows in logs/trades.csv.
- 27 Nov UPDATE: MOVER is now SHADOW-ONLY (MOVER_LIVE=False). 2-year backtest (research/mover/results.md, Alpaca SIP 5-min, 155 stocks,
  2,505 trades): -0.01R/trade, t=-0.48; lost 2024-25, won 2026Q1-Q2, lost 2026Q3; no variant better. The 40-day result was luck.
  Scan still logs picks to ideas/mover_scan.json. Open task: find a rule with t>=2 over 2 years on this same data pipeline
  (research/mover/long_bt.py fetch/test, workflow mover_long_bt.yml) before giving the Claude bot real size again.
- X floor 0.75 (X predicts move size only; shares already shrink with wider stops -> X 0.25 was a double cut: $17-$225 risk/trade on 24-25 Nov).
- Daily loss stop -$1,500; intraday gross cap 1.0x equity, one trade <= 25%; kill switch (KILL file / BOT_KILL var) + auto-kill at -$2,000 over 10 finished days;
  stale-price guard 10 min.
- Felix thinks the bot was over-protected (tiny P&L in a very volatile market): do NOT stack new size cuts without evidence they improve results.
- REJECTED (do not re-add without new evidence): Stocks-in-Play 5-min ORB (Zarattini/Barbon/Aziz 2024) -0.27R/trade on 1-min bars (155 stocks, 20 days);
  10 exit variants for idea trades (none better than current rules).
- Swing bot: live -$1,837 vs its own rules +$799 (3-25 Nov); gap = fixed bugs (20/23 Nov inverse leg during boost, 16-17 Nov twin orders). Rules unchanged
  (7 variants 2004-26, gate+inverse Sharpe 1.07 -> 1.15 in both halves). Event-risk overlay live net +$317 (neutral).
- New files: logs/trades.csv (every Claude trade with R), logs/audit.md, logs/swing_audit.md (flag = execution bug), ideas/news.json (Alpaca headlines every run),
  ideas/mover_scan.json. Systems check: also "Bot audit (nightly)", "Trade ledger (read-only)", and "[mover] slot" lines in logs/claude_<date>.md.
- Security: a repo Felix sent on 26 Nov (pspomyl2020/Hyperliquid-Trade-Bot) is MALWARE (downloads + memory-loads a Windows payload). Never run code
  from outside repos/downloads before reading it.

## 0. STANDING INSTRUCTIONS FROM FELIX (chat 9 Nov 2026) - these override older wording in the scheduled-task prompt
- His REAL eval plan is now v3s (eye-countable): TREND-A only if <= 2 VWAP crosses (9:30-10:30 NY), TREND11 only if <= 4 crosses (9:30-11:00), 9:30-anchored RTH VWAP.
  10-yr: v3s pass 26.5% / breach 0.3% / chop day -$356 (v3 ER version 27.5/0.3/-357, v2 25.3/0.7/-457). Fresh Sep-Nov 2026: 0/3 like v2. Forward: logs/plan_forward_v3s.md.
  Reason: free TradingView CME data is 10 min delayed, so ER can't be read live; crosses can be counted on his real-time Tradovate chart.
  Daily brief must give: stop pts AND ticks (pts x 4), 2R and 3R target ticks, MNQ count, both filters, yesterday's v3 result
  (python3 tools/day_check.py <date>) with v2 for comparison. First real trading day planned Tue 10 Nov (Day 1); CPI 10 Nov 14:30 Berlin, PPI 13 Nov.
- AUDIT 10 Nov 2026 (chat, independent re-implementation, research/audit_2026-11-10/RESULTS.md) - use THESE numbers in briefs:
  TREND-A +0.14R (t 3.2, 9/11 yrs; with <=2 crosses +0.18R, 10/11; walk-forward 2018-25 +0.22R t 3.3). TREND11 +0.02..+0.04R (t<=1.3) = no proven edge.
  Static-floor pass: 26.4% in 10 trading days, 37.5% in 21 (coin-flip direction per day: 20.9% / 29.1%). Old 29.6/31.8/40.6% were 3-5 pts high.
  Funded phase: trade 1 MNQ, not 2 (40% rule): >=1 payout 30% vs 18%. P(any payout per eval account) ~11%. EV ~ +$127 before the $39 (coin flip ~ +$30).
  Firm facts verified on help.toponefutures.com 10 Nov: static floor is checked in REAL TIME on equity; funded = EOD trailing locking at $50,100,
  DLL $1,000 soft, scaling 10 MNQ -> 20 at +$1,500 -> 30 at +$2,000 (EOD), news window +-2 min incl. stop/target fills (funded only),
  commission $1.90/MNQ round turn, activation $189 (25% off advertised), pay within 14 days, max payout $1,500, min $500.
  The eval was NOT bought on 9 Nov (plan_forward 'v2live' comment is wrong); buy planned 10 Nov -> real Day 1 = first trading day after purchase.
  Random-direction baselines must use ONE coin per day for both setups (independent flips hedge and understate the null).
- DONE 10 Nov: PAPER swing bot switched to 50/50 QQQ+SPY sleeves (commit d3384a4).
- Score the CLAUDE NQ account (now trades, min 1 MNQ) and keep the 9 Nov open-path list (section at the end) updated.


Data: NQ 1-min 2015-01 .. 2025-07-24 (HuggingFace mdelcristo/NQ-F_1min_OHLCV_Parquet), rebuilt to 5-min RTH bars NY time
(research/worker/build.py). Costs 1.5 NQ pts per trade. atr = mean RTH range of prior 10 days. vr = atr10 / atr60 (vol expansion).
Scripts: research/worker/*.py

## 1. Tested so far (count = multiple testing)
Inherited (before 7 Nov, other sessions): ORB30 -0.015R 4/11 yrs (no edge); TREND11 +0.05R 8/11; TREND-A +0.16R 11/11;
pass in 10 days @ $750: v1 40%, v2 37%, random 2 trades/day 37%, 1 trade/day 26%; FOMC days -0.77R (n=11) -> skip.

7 Nov 2026 (run 1) — ~100 cells in 4 families, all NQ only, no ES (no ES 1-min data yet):
- T1 reproduction: TREND-A 989 trades +0.133R, 9/11 yrs (15-20 +0.094, 21-25 +0.168). TREND11 2091 trades +0.014R, 6/11 yrs
  (15-20 -0.027, 21-25 +0.065). => TREND11 is WEAKER than the inherited figure; close to zero edge.
- T2 regime splits (vr quartiles, prior-day |ret| bins, atr/price quartiles) x 2 setups = 6 slices.
  TREND-A when vr>=1.5: -0.17R (n=101, 2/10 yrs, both halves negative, 20 separate episodes). TREND11 after a >3% day: -0.36R (n=96).
- T3 neighbour grid for vr>=1.5 (entry 10:00/10:30/11:00 x stop 0.2/0.25/0.33 x target 2/3R = 90 cells): 10:30 negative in all 12 variants;
  10:00 and 11:00 ~0. vr 1.3-1.5 band strongly positive (+0.2..+0.45R, n~65) — likely noise, non-monotonic.
- T4 eval pass rate (v2 = TREND-A + TREND11, $750, done after 1st loss, size <= room-150, 10 days):
  all starts 34.0% | starts with vr>=1.5: 39% | episode test (start 2 days after first vr>=1.5 day): 8/20 = 40%.
  SAME days/times/stops but RANDOM direction: 19.8% all, 19.1% high-vol  => v2 direction adds ~+14..20 pts pass rate.
  $500 risk instead of $750: 25.5% all, 32.6% high-vol (worse).
  Skip TREND-A when vr>=1.5: 33.3% all, 28.3% high-vol (worse). Skip when vr>=1.4: 32.9% / 23.5%. Skip both >=1.5: 33.2%/33.2%.
  => DEAD PATH: no vol filter for the eval. Fewer trades = fewer chances; pass rate is variance-driven.
- Breaches in sim: 0 (size rule). Typical failure = 3 losers -> room too small for even 1 MNQ (~$310 risk at 154-pt stop) -> dead account until timeout.

8 Nov 2026 (run 2) — ~25 more cells (total ~125 own + inherited). Scripts t2/q1/q2/q3/fresh/es.py.
- OVERLAP: on 688 of 833 days with both signals, TREND-A is STILL OPEN at 11:00 and TREND11 is the SAME side (0 opposite) -> TREND11 is mostly an add-on.
  TREND11 same side as A +0.10R (805, 8/11 yrs); opposite -0.32R (n=28); on days without A -0.03R (1258, 3/11 yrs).
- REALISTIC pass sim (overlap; B sized on room minus A's open risk; done-after-loss only blocks new entries):
  v2 $750 = 25.3% pass / 0.7% breach (15-20 23.6%, 21-25 27.4%). The old 34-37% was a sequential-sim artefact.
  RANDOM direction, same times/stops: 18-22%. => v2 edge adds ~+5 pts.
  Variants (all worse or equal): skip B if A open 21.3%; B only on A days 24.4% (0 breach); B half if A open 23.5%; A only 9.8%;
  A $1000 + B $750 25.5% but breach 2%; A $1200 no add 24.7%; A $1500 only 22.4%. => keep v2 $750 as is. DEAD: size/variant tweaks.
- Fresh data yfinance 28 Aug-6 Nov 2026: TREND-A -0.15R n=17, TREND11 +0.23R n=29 (tiny samples, not a signal). ATR10 616 pts -> stop 154 -> 2 MNQ.
- ES check (HF Khanhpham1992/es-futures-1m, 2020-11..2024-07, only 458 full days, cost 0.5 pt): TREND-A 0.4% +0.03R n=105 (2/4 yrs);
  scaled 0.3% +0.13R n=142 (4/4 yrs); TREND11 -0.02R n=344. => TREND-A weakly confirmed on ES; TREND11 alone not.


8 Nov 2026 (chat session, 05:30 Berlin) - scen.py + window test (~13 cells):
- Monday-scenario test of v2 on ANALOG days (a -3% NQ day in prior 3 sessions AND vr>=1.3; n=82 days, ~13 episodes, 2015-2025):
  v2 -0.07R/day (all days +0.06R); TREND-A -0.10R (n=47), TREND11 -0.02R (n=66); both lose on 23% of days (all days 14%) -> ~-$1,500 days more common.
  Worst analog scenarios: morning move then reversal -1.39R/day (n=5), gap down V -1.07R (n=7), chop -0.82R (n=7). Best: flat open trend up +0.80R (n=8).
  Tiny samples. NOT a reason to change rules (vol filters already tested worse for pass rate, see 7 Nov). Use as expectation-setting only.
- Window length (firm allows 30 calendar days, plan uses 10 trading): v2 pass 10d 25.4% | 15d 27.2% | 21d 27.4% (random 19-21%), breach 0.7% all.
  => longer window adds ~2 pts only; most fails are "dead account" (room too small for 1 MNQ), not timeouts.
- Firm facts checked 8 Nov (toponefutures.com): Elite Access $39 + Buy-1-Get-1 with code (2 accounts), $35 eval reset, activation on pass 50K = $189, 30-day window.
  Two SEQUENTIAL attempts at ~25% each -> ~44% at least one pass. Do NOT run both accounts at once (copy/multi-account rule risk).


8 Nov 2026 (chat session, 06:00-07:00 Berlin) - ~90 more cells (battery.py, t3grid.py, port.py, swing_trend_filter.py):
- NQ battery 2015-25 (cost 1.5 pt): last-30-min momentum (Gao et al.) NEGATIVE t-3.9 (dead, gross ~0); gap fade 0; lunch fade -;
  open drive +1.7bp ns; overnight long +2.5bp t1.5; after -1%/-2% day long intraday +12/+23bp t1.6/1.8 but QQQ 1999-2014 = 0 -> dead;
  Monday long +10bp t2.1 10/11 yrs but QQQ 1999-2014 -5.9bp -> dead (multiple testing).
- PM trend at 13:30 (move from open >=0.5% + VWAP side, hold to close): all 36 grid cells positive, 13:30 0.5% +6.7bp t3.05, Sharpe 0.95 alone,
  corr to B&H 0; BUT fresh QQQ 1h (Jul 2025-Nov 2026, n~150) -3.5bp t-0.9 and 2024 negative -> NOT adopted. Re-check after 6 more months.
- Eval size ladders (q3 sim): none beat flat $750 (25.3%): up after +1000 24.3%, start 1000 25.0% but breach 3.2%, flat 1000 25.5% breach 3.7%,
  flat 500 20.2%. DEAD path.
- NVDA earnings next day: TREND-A +0.24R n=17, TREND11 -0.18R n=33 (tiny) -> trade normally.
- SWING (QQQ daily 2000-2026, costs 3bp + margin): v3 23.6%/yr Sharpe 0.82 maxDD -67%; + core=0 below 200d MA: 23.1% 0.92 -42%
  (MA100/150/250, x0.5 all better; SPY 0.75->0.92; both halves; ibs 0.05-0.20 and vt 0.15-0.25 neighbours 0.79-0.94; no-margin cap 1.0: 18.1% 0.87 -35%).
  B&H QQQ 8.3% 0.43 -83%. ADOPTED in swing_v3.py (8 Nov).
  3% protective stop (added 6 Nov): CAGR 23.1->19.2, Sharpe 0.92->0.81, maxDD -42->-50; 2%/4% also worse -> REMOVED.
  With X_swing+inverse (2002-26, VXN): MA200+X 26.2% Sharpe 1.14 maxDD -29% vs old live (no MA, X) 28.5% 1.05 -38%. Keep X_swing.


8 Nov 2026 (chat, 08:00) - eval-legal overnight + no-TREND-A afternoon:
- Top One rule (official help): flat by 4:10 PM ET (auto-close ~4:00), trading resumes 18:00 ET -> holding 18:00 -> next day is LEGAL within one trading day.
- NQ long windows 2015-25, cost 2 pt: 18:01->09:29 +1.55bp t1.1, 2021-25 -0.44bp (dead); 18:01->02:59 +1.1bp t1.1; 03:00->09:29 -2.4bp t-2.2 (short side ~+0.8bp after costs: dead); 20:00->09:29 +0.7bp. No eval-usable overnight edge.
- PM13:30 only on days WITHOUT a TREND-A signal: NQ th0.5% n=457 +7.9bp t2.5 8/11 yrs; QQQ fresh n=63 -0.3bp (flat, not negative). Candidate for a zero-cost forward log, not for real use.
- Claude bot so far: 3 active days +218 / -561 / -85 = -428 (too few trades to judge).


8 Nov 2026 (chat, 08:30) - paths 2+6:
- PATH2 fresh NQ 5m (31 Aug-6 Nov 2026): PM13:30 on no-TREND-A days n=9, -17.8 pts avg, total -160 pts. Stays NOT adopted.
- PATH6 funded Elite Access 50K sim (v2 daily R 2015-25, EOD DD $2,000 locking at +$100, DLL $1,000 soft, buffer $2,000 + $500 min,
  5 days >= $250, best day <= 40% of profit, 60-day horizon): risk $300 -> first payout 34% (breach 61%), $500 26%, $750 31% (breach 67%),
  avg first payout ~$1,700-2,000 gross. Per account (pass 25%): EV ~ +$70 if activation $189; ~ -$6 if activation $499 (sources disagree -> check at checkout).
- Austria: not on Top One restricted list (Armenia -> Azerbaijan, no Austria). Never use a VPN.


9 Nov 2026 (run 3, 04:47) - news830.py (~12 cells: data-day split x 2 setups, shock tercile, weekday):
- 8:30 ET data days detected from NQ 1-min (08:30 bar volume >= 3x pre-8:30 mean; 21% of days; catches all 2024-25 CPI/PPI dates).
  TREND-A: data days +0.145R n=231 (9/11 yrs) vs other +0.129R. Big shock top 1/3 +0.205R n=76. TREND11: data days +0.083R vs other -0.005R.
  Real CPI dates 2024-25: TREND-A +0.45R n=9, TREND11 +0.13R n=12. PPI: +0.48R n=6 / +0.15R n=13.
  Post-hoc weekday split: TREND-A on Tue/Wed data days -0.19R n=66 (3/10 yrs, halves +0.20 / -0.31) - not robust; mid-month Tue-Thu -0.02R n=67.
  => NO CPI/PPI skip rule. Trade CPI Tue 10 Nov and PPI Fri 13 Nov normally (release is 14:30 Berlin, before any entry). DEAD: news-day filters.
- ADDED (paper): PLAN=v2live in tools/plan_forward.py + eval_forward.yml = exact shadow of the real eval from 9 Nov (logs/plan_forward_v2live.md).

10 Nov 2026 (run 4) - static.py/static2.py (~16 cells, v3s filters, INTEGER MNQ contracts, max 30, room-150 rule):
- STATIC floor $48,000 (Elite Access bought 2-16 Nov). Pass/breach % (all | 15-20 | 21-25), random-direction pass in [] (3 seeds):
  trailing $750 10d 25.3/0.2 | static $750 10d 29.6/0.3 (29.3, 29.9) [21,16,21] | $1000 32.1/0.8 [25,20,24] | $1250 32.7/0.7 [27,22,25] | $1500 32.7/0.8 | $2000 32.1/0.9
  A$1250+B$750 31.9/0.3 | room/3 22.3/0 | room/2 26.9/0.
  WINDOW (static): $750 15d 36.2/0.3 | 21d 40.6/0.3 (38.8, 43.0) [31,24,30] | $1000 21d 38.0/0.8 | $625 21d 40.7/0.2 | $500 21d 34.9/0.0 | trailing $750 21d 31.7.
  => With a static floor, TIME is the lever, not size. Keep $750 (2 MNQ now) and keep trading the whole 30-calendar-day window (to ~8-9 Dec) if not passed by 20 Nov.
     Bigger size adds +2-3 pts at 10d but less edge over random and 3x breach. Recommendation for him, not a rule change by me.

11 Nov 2026 (night run, cond.py / es_gap.py, ~40 cells):
- CONDITIONAL sizing from -$662 (his Day-1 loss), static $48k floor, v3s, size guard n*risk <= room-$150:
  20 trading days left: $750 26.3% pass / 0.3% breach (15-20 25.5, 21-25 27.3; coin-flip direction 18-20%) | $500 21.1 | $1000 24.4 | $1250 23.1 | 1 MNQ fixed ~0.
  9 days left (to 20 Nov only): $750 16.3 | $1000 18.6 | $1250 19.3 (random 10-16%). From 0: $750 27.5 / $1000 30.6.
  => keep $750 and use the whole 30-day window (~9 Dec). Bigger size only helps if he insists on finishing by 20 Nov, and less than random gains.
  The guard matters: after one more loss (room ~$650) 2 MNQ ($676) no longer fits -> 1 MNQ.
- GAP DIRECTION (NQ, v3s filters): trades WITH a >0.3% gap: TREND-A +0.34R n286 10/11 yrs, TREND11 +0.19R 9/11; flat gap TREND11 -0.10R 5/11;
  neighbours 0.1-0.75% all same sign. ES 2020-24 (roll days removed): does NOT replicate (TREND-A with-gap +0.09..+0.16R but 2/4 yrs negative,
  TREND11 flat-gap +0.09R). => DEAD as a rule (fails ES check). Do not tilt size by gap.

12 Nov 2026 (night run, rules_cmp.py, ~10 cells + 3 coin-flip seeds each) - SAME v3s plan ($750, room-150 guard, whole MNQ) under prop-firm RULE TYPES:
- 21 trading days (30-day window) pass/breach: STATIC $2k floor 40.7/0.3 (15-20 38.8, 21-25 43.3; coin flip 29-33) | EOD trailing $2k 31.8/0.2 (coin 22-27)
  | EOD + 50% consistency (best day <= 50% of profit at pass) 17.8 | EOD + 40% consistency 11.8 | EOD + DLL $1,000 30.1/0.0
  | INTRADAY trailing $2.5k (Apex-type, MFE approx) 29.4/2.4 | INTRADAY trailing $2k 23.8/9.0 | EOD no time limit (60 d) 31.9 (time beyond 30 d adds ~0).
  10 days only: static 29.6, EOD 25.4.
- => Rule type matters more than any setup tweak: static floor +9 pts vs EOD trailing; an EVAL consistency rule roughly HALVES the odds (avoid);
  intraday trailing costs ~2-8 pts and adds breach risk. Top One Elite Access static-floor offer = purchases 2-16 Nov (checkout note seen 9 Nov) -> buy by Mon 16 Nov or lose it.
  Brand rules (Topstep/Apex/Lucid/Tradeify) not verified tonight (search gave only 3rd-party pages); compare at checkout by rule TYPE.
- CORRECTION: memory (11 Nov 10:06) says the eval was NOT bought yet -> 10-11 Nov "real Day 1/2" in these notes were shadow only (v3s/v2live).

13 Nov 2026 (night run, cal.py, ~24 cells: 7 calendar tags + 5 opex-week bins x 2 setups, v3s filters, 1 coin-flip seed):
- Question: do calendar days in his window (opex week 16-19 Nov, opex Fri 20 Nov, pre-Thanksgiving Wed 25 Nov, Black Friday half day 27 Nov) need a rule?
- TREND-A (n794, +0.18R): opex week Mon-Fri +0.08R n176 vs other weeks +0.16..+0.29R. BUT halves split: 15-20 -0.02, 21-25 +0.19 (positive).
  Mon-Thu only ~0.00R (n143, 6/11 and 5/11 yrs). Monthly opex Fri +0.28R n23. TREND11 opex week -0.01R vs +0.02..+0.13 other weeks (TREND11 ~0 anyway).
  Day range opex week 0.96x of 10d avg vs 1.05x normal (consistent with dealer pinning, but small).
  => DEAD as a skip rule: fails the both-halves test, and skipping costs pass rate (fewer trades). Trade opex week normally.
- Pre-Thanksgiving Wed / Black Friday: n=2-10, range only 0.67-0.72x normal -> no stats possible. Practical rule: Black Friday 27 Nov is a half day
  (CME equity close 13:00 NY = 19:00 Berlin); TREND trades must be flat before that; Thanksgiving Thu 26 Nov closed.
- Prior studies used only days with >=70 5-min bars -> half days were always excluded (no effect on old numbers).
- Fresh 13 Nov: ATR10 735 pts (incl. 12 Nov) -> stop 184 pts = 735 ticks -> 2 MNQ ($735). Shadow 12 Nov: v3s TREND-A +$290 (2 MNQ), TREND11 (4 crosses = limit) -$353 (1 MNQ, room rule) -> day -$63; v3s since 9 Nov -$672. v2live +$290 (TREND11 skipped, stop too wide). v1 -$832.

14 Nov 2026 (night run, oos1h.py, ~16 cells) - TRUE OUT-OF-SAMPLE check of TREND-A after the HF data ends (25 Jul 2025 -> 13 Nov 2026):
- Method: 1h bars aligned at 9:30 (QQQ, SPY from yfinance, Dec 2023-Nov 2026). Calibration: 1h version on NQ 2015-25 = +0.140R vs exact 5-min +0.149R,
  same signals 999/1000, trade R corr 1.00 -> the 1h approximation is fine. QQQ vs NQ exact on the same days (Dec23-Jul25): same side 153/153, corr 0.92,
  but QQQ shows +0.07R where NQ shows +0.14R (QQQ proxy reads ~0.07R LOW).
- QQQ OOS Jul25-Nov26: n143 -0.04R (opt. intrabar +0.04R), se 0.11. Jul-Dec 2025 +0.13R (n35); 2026 -0.10R (n108, se 0.12); quarters 26Q1 -0.18, Q2 +0.16, Q3 -0.23, Q4 -0.13.
  Bias-adjusted 2026 ~ -0.03R. SPY OOS -0.19R (n68), SPY in-sample also ~0. Post-hoc: OOS longs +0.08R n76, shorts -0.18R n67 (not a rule, 1 split).
- => No sign of the +0.14R edge in 2026 (about 1.5-2 se below it). Not proof it is dead, but plan odds should be quoted at COIN-FLIP level:
  static floor ~21% in 10 days / ~29-33% in the 30-day window (not 26% / 40%). EV of the $39 eval at coin flip ~ -$10 -> a fair lottery ticket, no edge.
  Rule stays the same (no better rule exists); size/window advice unchanged (static floor > everything else, $750, use the whole window).
- Systems: market watch trigger 'v2' cron is '52 14 * * 1-5' = ONLY the 14:52 run exists since ~11 Nov. The '09:52/11:52 did not reach GitHub' PROBLEM lines
  are not failures: those runs are not scheduled. Not changed by me (may be his usage choice) -> asked him. Stale pre-cloned folder: shallow clone (depth 50)
  + ~50 bot commits/day -> no common commit -> 'divergent branches'. Fix for any run: git fetch origin main && git checkout -B main origin/main.
- Shadow v3s after 13 Nov (TREND-A short -$740, TREND11 short -$370): -$1,782 after 5 days, room $218 -> the shadow account can no longer take 1 MNQ (dead).
  v2live -$1,694, v3 -$1,491, v1 -$1,251 (day 7/10). Fresh record now 0 passes in 4 attempts (Sep-Nov sim 0/3 + this one heading to fail).

15 Nov 2026 (night run, bold.py / bold2.py / bold_fresh.py / bold_eod.py, ~50 cells; NEW FAMILY: bet geometry, not edge):
- Question: if TREND-A has no edge in 2026 (14 Nov OOS), what plan maximises PASS odds? Zero-edge math (gambler's ruin): P(+3000 before -2000) <= 40%,
  reached with FEW LARGE bets. Test on NQ 5m 2015-Jul 2025, entry 10:30 NY, stop 0.25 x ATR10, costs $2.40/MNQ, guard n*risk <= room-150, static floor.
  fixed $750 2R (= current plan geometry, coin-flip direction): 10d 21.7% | 21d 31.8%.   fixed $750 3R 25.8/32.4 | $1000 2R 27.4/32.3 | $1500 2R 27.8/31.0.
  BOLD (risk min($1,000-1,850, room-150), target = rest of +$3,000 in ONE trade, else exit 15:55): 10d 36.3-37.2% | 21d 38.1-39.0%. Breach 0 (stop+guard).
  Halves bold $1500 10d: 15-20 35.6 / 21-25 39.4 (fixed 25.1 / 31.4). 18 neighbours (entry 10:00/10:30/11:00 x stop .15/.25/.35 x coin/momentum):
  bold 33.3-38.0% at 10d vs fixed 16.5-23.2% - ALL 18 better (+11..+19 pts); 21d bold 34.8-39.6 vs fixed 24.1-35.9 (all better).
  Direction = 9:30->entry momentum ~= coin flip (+0..+2 pts). EOD trailing instead of static: bold 34-35% vs fixed 19-25%.
  FRESH NQ=F 5m 21 Sep-13 Nov 2026 (30 overlapping 10-day starts): bold 33-34% vs fixed 7-12% (coin). Forward-style replay of v4b from 22 Sep: 1 pass / 1 dead / 1 running.
  => Not an edge (no strategy has one now); it is the best way to spend $2,000 of room on a coin flip. Top One eval: min 1 trading day, no eval consistency
  rule (tradetanto, 3rd party) -> a 1-day pass is allowed. Funded phase is a different game (40% consistency, DLL) -> bold play only for the EVAL.
- AUTO-ADOPTED (paper): PLAN=v4b in tools/plan_forward.py + eval_forward.yml (logs/plan_forward_v4b.md, from 16 Nov, static floor, 21 days).
  Real eval rule NOT changed -> recommendation sent to Felix.
- Monday 16 Nov sizing: ATR10 672 -> stop 168 pts = 672 ticks. v3s: 2 MNQ ($672). Bold: 4 MNQ ($1,344+$10), target ~376 pts on day 1.

16 Nov 2026 (night run, bold_preclass.py / bold_fresh_pc.py, ~30 cells; total own+inherited ~520):
- Question: his classes are 16:00-18:00 Berlin Mon-Thu, the bold play enters 10:30 NY = 16:30 Berlin (in class). Does it work BEFORE class?
- NQ 5m 2015-Jul 2025, same sim as bold2.py (static floor, guard, $2.40/MNQ), bold $1,500 vs fixed $750 2R, coin (3 seeds) / momentum:
  entry 09:35: bold 10d 34.8-37.7% (fixed 18.0-21.1) | 09:45: 34.8-39.1 (fixed 18.1-22.3) | 09:55: 34.6-37.6 (fixed 17.8-21.5) | 10:30 ref 33.8-38.0 (fixed 18.6-23.2).
  All 18 pre-class cells (3 times x stop .15/.25/.35 x coin/mom): bold > fixed by +13..+19 pts; halves 15-20 32-38%, 21-25 36-42%. 21d bold 35-40%.
  FRESH NQ=F 22 Sep-13 Nov 2026 (29 starts): 09:45 bold coin 29% / mom 28% (fixed 11/7); 09:55 38/24 (fixed 23/10); 10:30 32/31 (fixed 9/7).
- => Entry time does not matter for the bold play (it is geometry, not edge). He can place it at 15:45 Berlin with a bracket (stop + target) and go to class.
  Close anything still open by 21:55 Berlin (firm auto-closes ~16:00 ET = 22:00 Berlin).
- AUTO-ADOPTED (paper): PLAN=v4p (09:45 NY entry) in tools/plan_forward.py + eval_forward.yml (logs/plan_forward_v4p.md, from 16 Nov). Replay test from 1 Oct: 1 pass / 1 timeout / 1 running.
- Systems: all Fri 13 Nov runs green, weekend only the 3 manual eval_forward dispatches (green). No Claude positions (claude_pnl_total -$618). Swing: SPY 19 + BIL 392.
- Gmail: no Top One purchase/confirmation mail in the last 10 days -> eval most likely still NOT bought. Static-floor offer ends TODAY 16 Nov.
- Week news (tradingkey): Mon Empire 14:30 Berlin; Tue retail sales 14:30, NVDA after close (22:20 Berlin); Wed housing 14:30, FOMC MINUTES 20:00 Berlin (not a decision -> no skip);
  Thu Walmart pre-market; Fri UMich. NVDA next-day (Wed): earlier test TREND-A +0.24R n17 -> trade normally.
- Monday sizing: ATR10 672 -> stop 168 pts = 672 ticks. v3s 2 MNQ ($672), 2R = 1,344 ticks, 3R = 2,016 ticks. Bold: 4 MNQ ($1,354 incl. costs), target 376 pts = 1,505 ticks.
- event_risk 13 Nov 0.40 'down': NQ RTH -1.2% (open 28,391 -> close 28,038), range 704 (normal) -> direction right -> tally 6/7 (needs 10+ days; ~7 scored).

17 Nov 2026 (night run, afterloss.py, ~40 cells; total own+inherited ~560):
- Question: both bold paper variants lost day 1 (-$1,354, room $646). What now: keep going, go small, or reset?
- State table (NQ 5m 2015-Jul 2025, entry 09:45, stop .25 ATR, coin x3 seeds, static floor, guard): P(pass) by start balance, 9 / 20 days left:
  B=0: bold 34.8/35.9 | fixed $750 2R 20.2/30.3.  B=-350: 27.4/28.2 (fixed 16.8/24.8).  B=-700: 20.7/21.5 (12.2/18.3).
  B=-1000: 15.1/15.7 (9.0/13.6).  B=-1354: bold 8.2/8.6, all-in 8.4/8.8, fixed 4.1/7.1, 1 MNQ only 0.2/0.5. Halves (-1354, 20d all-in): 8.5 / 9.1.
- Top One help (intercom 'challenge account reset fee'): reset $39 (50K), for BREACHED Elite accounts, within 14 days of the breach, recreated with the
  SAME target and drawdown parameters (=> keeps the static floor even though the promo ended 16 Nov). Voluntary reset of a live account not confirmed.
- => After a bold loss: keep the bold play (all of room-150; ~8-9% pass), never shrink to 1 MNQ (~0.5%). If it breaches: reset for $39 (fresh ~36%) instead of
  buying a new account (new ones likely have EOD trailing: bold 34-35% vs static 36%, small difference). Paper v4b/v4p already restart after a breach (no code change).
- Systems 16 Nov: all runs green (Claude bot, swing x5, NQ log, tests, eval forward). No Claude positions overnight. Swing: SPY 9 + BIL 459.
- Score 16 Nov: v3s TREND-A short stop -$677 (fresh-account basis), TREND11 none (3 crosses, above VWAP). v2live skipped (room), v3 -$339, v1 ORB -$330, v4b/v4p -$1,354 each.
  Claude bot -$711 (TREND-A rule -$750; weak_S RBLX/ARM/HOOD ~+$39). TREND-A rule on paper since 12 Nov: +562, -760, -750 = -$948.
- event_risk 16 Nov 0.35 (chip selloff into NVDA): NQ down day, range 482 (small) -> direction right -> tally 7/8 (~8 scored; judge at 10+).
- No gmail purchase confirmation found (3 days). 17 Nov news: retail sales 14:30 Berlin, NVDA after close ~22:20. Wed FOMC minutes 20:00 (no skip). ATR10 642 -> stop 160 pts.

18 Nov 2026 (night run, tools/live_scorecard.py + research/worker/exits_recent.py + ipo study, ~30 cells; total own+inherited ~590):
- LIVE SCORECARD (new tool, logs/live_scorecard.md; trades re-scored on yfinance 5m, planned risk; real 17 Nov +$374 vs re-score +$435 = close):
  23 Claude trades since 3 Nov (all inside last 20 trading days): weak_S 13 / -0.40R / -$493 | news 4 (2 never filled) / +2.04R / +$513 |
  TREND-A 3 / +0.26R / -$731 (big $750 risk on the losers) | gapfade_L 2 / +0.03R | gapfade_S 1 / -0.75R. Real Claude P&L last 20d -$955, swing -$926.
  No tag has 20+ trades -> NO size decision (rule needs 20+). TREND-A x0.5 already automatic (QQQ last 60d 21 trades -3.35R, state up to date 17 Nov 22:32 UTC).
  Regime agent: 2 days, effect $0 (too early). event_risk 16 Nov 0.35 down -> 17 Nov QQQ -1.5% = right (tally 7/8, see journal).
  SHADOW (logs/shadow_score.md): 5 skipped 17 Nov 14:52 'too late' shorts -> +0.51R if taken (INTU +0.55, UNH +0.14, NKE +0.12, MSTR -0.22, SMCI -0.08) = noise, keep the late cut-off.
  Winner management: deployed 15:04 NY 17 Nov, 1 run with R lines (CRM +0.99R best, NOW +0.86R, HOOD -0.45R) -> no stop moved (none reached 1R), no error, no loosening. OK.
- EXITS on RECENT data (exits_recent.py, 128 liquid stocks, yfinance 5m 25 Aug-17 Nov 2026, replica of weak_S at 09:55/11:55 with 15-min delayed signal,
  stop VWAP+0.25 ATR, 3 bp/side, management only every 30 min like the sparse bot runs): weak_S n167: fixed 2R +0.043R | NEW rule (BE 1R, trail 1R from 1.5R, 4R) +0.061R
  | no target (15:35) +0.074R | 3R +0.060R. Paired new-minus-2R +0.018R (se 0.029); top-5 days 23.6R vs 19.6R, worst-5 days identical -13.7R
  => the 17 Nov winner rule is confirmed (same losses, bigger best days). Keep. strong_L mirror n170 ~-0.02R (no long RS setup to add).
  weak_S by time: 09:55 +0.22R n61 (last20 +0.42, prev40 +0.08) vs 11:55 -0.03R n106 (last20 +0.08, prev40 -0.09); months 09:55: Sep -0.27, Oct +0.69, Nov +0.13.
  Live bot says the opposite (09:5x weak_S -0.65R n4, 11:5x +0.27R n8) -> NOT acted on; re-check when live weak_S has 20+ trades.
- IPO FIRST DAYS (51 big US IPOs 2017-2025, daily yfinance): day-1 first-trade open -> close median -3.0%, mean -1.3%, up 35%, std 12.7%; day 2 open->close median -1.4%, up 45%;
  day-1 close -> day-5 close median +4.2% (std 23). Since 2023 (n24): d1 median -2.6%, up 33%.
  ADOPTED (paper): claude_bot.py rejects any idea in a stock with < 3 daily bars (IPO days 1-2), tests/test_new_listing.py (in CI). Anthropic IPO first trade 19 Nov.

19 Nov 2026 (night run; no new research cells - systems fix + scorecard day; total own+inherited ~590):
- SYSTEMS: all 18 Nov runs green EXCEPT swing run 44393368706: two scheduled swing runs from different cron queues (delayed "*/5 19" + "*/5 20")
  both traded at 15:54:00 NY. Run A closed the QQQ short (-0.32x -> 0, MA200 filter) + bought 12 SPY + sold 101 BIL; run B crashed on close_position
  ("insufficient qty, held_for_orders 12"). No double trade this time, but a twin BUY would have doubled size.
  FIX (commit e3c6c47): every swing order has client_order_id swing-YYYYMMDD-SYM-step; broker refuses the twin -> run stops cleanly; flip uses a plain
  order instead of close_position. tests/test_swing_twin.py (8 checks, in CI, tests.yml now also triggers on swing_v3.py). Checked: local tests 5/5,
  CI green, dry run on GitHub OK (QQQ 0x HOLD, SPY 0.60x->0.62x HOLD). Swing now: SPY 20 + BIL 371, no QQQ.
- Claude bot 18 Nov: +$101 (COIN/CRM/NVDA shorts flattened 15:37; best NVDA +0.63R -> no stop moved, no errors, no loosening). No overnight positions.
  TREND-A skipped (5 VWAP crosses). TREND-A last 60d (state) 20 trades -2.43R -> x0.5 stays.
- SCORECARD (27 trades): news 5 / +3.86R / +$633 | weak_S 13 / -0.40R | TREND-A 3 / +0.26R / -$731 | rs 2 -0.25R | gapfade 3 ~-0.7R | newsreact 1 +0.79R.
  No tag at 20 trades -> no size change. Real Claude last 20d -$854; swing total -$972.
- SHADOW: 20 skipped ideas = +3.53R if taken (skipping cost money). 09:52 "no thesis / at VWAP" skips +4.8R (UNH +1.86 target, LOW +1.44, HD +0.81);
  late 14:52 skips ~-0.5R. n=20 -> noise; candidate rule at 40: take skipped 09:52 ideas at half size if avg > +0.3R.
- event_risk 18 Nov 0.30 down (IPO, hawkish Fed): QQQ +0.4% close but Nasdaq faded from the open, Dow -1.1% -> half right (tally ~7.5/9).
- Regime agent: 3 days, effect $0.
- HQ: hq_export now reads hq/events_upcoming.csv (past days dropped, next 8 days, Berlin date) + today's regime events.
- Coach: his trainer/journal/critique stores are EMPTY (nothing to answer). Felix data unchanged since 18 Nov.
- News 19 Nov: ANT priced $83 (above 70-78), 980M sh, ~$81B; Fed minutes hawkish (Waller 50 bp Dec); NVDA -2.9% 5th day (Huang stepped down, board won't reinstate).

20 Nov 2026 (night run, orb_long.py / orb_eval_size.py, ~45 cells; total own+inherited ~635):
- EVAL BOUGHT: Gmail 19 Nov 16:34 Berlin, order #772722/3 = 2 x Elite Access 50K (Black Friday, BOGO) for $39. No eval day logged in HQ yet -> Day 1 = Fri 20 Nov.
- ORB 30 (his real setup) 10-YEAR SANITY CHECK of the recent filter test (research/orb1119, 49 days: base +0.65R n41, with-gap +0.99R, against +0.25R, VWAP = no change).
  NQ 2015-Jul 2025, cap scaled to vol (40 pts @ ATR 650 = 0.0615 ATR), 3R, cost 1.2 pts: all -0.26R n2299 (1/11 yrs; low-vol years crushed by cost/tiny stops);
  ATR% top quintile (2.0-7.4%, now ~2.4%) -0.00R n460. VWAP side: 100% of breaks already agree -> VWAP filter is a no-op (dead).
  Gap filter with his cap: with -0.25 / against -0.27R; high-vol with +0.02 / against -0.02 -> NOT confirmed. Wider stops (2x cap / no cap): against-gap clearly worse
  (cap2x 0/11 yrs -0.22R; high-vol nocap with +0.14R t2.0 vs against -0.15R t-2.2, both halves) -> only matters if he widens the stop. 8:30 data days nocap +0.07R 7/11 (weak).
  => Recent +0.65R is the regime, long-run analog ~0R. No filter for the real rule. ORBG paper account keeps running as the forward test.
- SIZE for his ORB plan (static floor, +$3,000, 21 days, guard n*80+fees <= room-150): last 49 days pass 2 MNQ 3% | 3 MNQ 41% | 4 77% | 6 92% | 8 82%;
  10-yr high-vol starts 0.7 | 6.1 | 13.9 | 23.5 | 28.0%. Fails 0-0.4% (guard), 'dead' rises with size. => his 2-3 MNQ plan is too small; 5-6 MNQ recommended (his call).
- Systems 19 Nov: all runs green (16 bot, 7 swing, 2 tests, 3 HQ, NQ log, eval forward). No Claude positions overnight. PANW newsreact long stopped in 15 min,
  PDD flat-ish, AMD [rs] short only $12 risk (x0.5 tag x0.5 regime x X 0.58) best +0.94R (no stop move, <1R). Day -$157. 09:07 regime check missing 18+19 Nov (only 10:07 ran).
- SCORECARD 30 trades +1.91R / -$875 planned: news 5 +3.86R | newsreact 3 -1.28R | weak_S 13 -0.40R | rs 3 +0.19R | TREND-A 3 +0.26R (-$731) | gapfade 3 -0.72R.
  No tag at 20 -> no size change. Real Claude last 20d -$1,011; swing since start ~-$1,357 (equity-based). trend_a_last_60d 20 trades -2.43R (current) -> x0.5 stays.
- SHADOW 29 skips +1.94R; 09:52 skips 10 ideas +4.2R (18 Nov +4.9, 19 Nov -0.65). Decide at 40.
- event_risk 19 Nov 0.20 'no specific shock' -> QQQ -3.9% open-to-close, NQ range 1,279 (2x ATR) = WRONG (tally ~7.5/10). Regime x0.5 'event' (IPO) was the right call
  for TREND-A (no signal anyway, 5 crosses). NQ close 26,590 at the low; ATR10 649.
- Coach stores (trainer/journal/eval days/critiques) still EMPTY.

- 2026-11-21 (Sat, night): systems OK (all 20 Nov runs green: 17 bot, 6 swing, 2 HQ, tests, NQ log, eval forward; no Claude positions; MU winner mgmt worked: BE at 1R, trail, target raised to 4R).
  BUG FOUND+FIXED: TREND-A counted VWAP crosses on IEX bars (2-3% of volume). 12-20 Nov IEX vs full-volume (yfinance): same decision 6/7 days; 20 Nov IEX 4 crosses -> skip,
  full 2 -> SHORT that hit 2R (+$1,500 at $750 in regime_score). Now pick_plan_bars(): yfinance bars if 12 bars ending 10:25, else IEX. tests/test_plan_bars.py (5) in CI green; real-data run 16-20 Nov = scorer.
  ORB 2nd try after a stop (research/worker/orb_second_try.py, NQ=F 5m 50 days): any side +0.05R n19 (total +25.5R -> +26.4R, worst day -1R -> -2R), opposite n3, same -0.07R n17 -> DEAD (one ORB trade/day).
- SCORECARD 32 trades +5.53R / -$799 planned: news 5 +3.86R | newsreact 5 +2.34R | weak_S 13 -0.40R | rs 3 +0.19R | TREND-A 3 +0.26R | gapfade_S 1 -0.75R | gapfade_L 2 +0.03R.
  No tag at 20 -> no size change. Real Claude last 20d -$936; swing total -$2,727 (lost ~$1.5k 20 Nov on IBS dip-buy). trend_a_last_60d 22 trades -1.35R -> x0.5 stays.
- SHADOW 42 skips +7.88R. 09:52 skips 15 at +0.46R (passes the +0.3R bar) BUT only 4 days, falling week: skipped shorts +0.33R (n34), longs -0.42R (n8) = market beta.
  NOT adopted; new bar: 09:52 skips over >= 10 different days.
- regime agent: 5 days, effect $0. event_risk 19 Nov 0.35 down -> right. His eval Day 1 (20 Nov): ORB paper short stopped same bar (-$81/MNQ); no eval day logged in HQ.

22 Nov 2026 night (Sun) - ORB 30 by situation (research/worker/orb_cond.py 10-yr, orb_cond_recent.py last 60d; ~16 cells):
- 10-yr all -0.26R (n2372); high vol q5 +0.00R (n475). Thanksgiving week +0.05R (n35; 15-20 +0.38, 21-25 -0.35) = noise. Half days ~0R (n73).
- After 5-day NQ <= -6%: -0.41R (n58, both halves). After prev day <= -3%: -0.42R (n65, both halves); in high vol -0.33R (n48).
  BUT prev <= -2% in high vol +0.06R (n88), <= -1.5% -0.05R -> not monotonic = threshold noise. Recent 60d: after prev <= -1% -0.14R (n9) vs +0.77R (n31).
  => DEAD as a filter (no skip/half-size rule). Coaching only: no size-up after crash days. No change to his eval rule.
- Weekend: no bot runs, no positions, scorecard unchanged (32 trades, weak_S 13, no tag at 20).

23 Nov 2026 night (Mon 01:17) - ORB 30 EXITS (research/worker/orb_exits_recent.py 50 days, orb_exits_10y.py 10-yr; ~22 cells; total own+inherited ~675):
- Recent NQ=F 5m 14 Sep-20 Nov (42 trades, stop first on same bar): 3R bracket held to 15:55 +24.5R (+0.58R/trade, halves +10.2/+14.4) | 3R closed at 11:30 NY (17:30 Berlin) +20.2R
  | 2R +16.7R | 4R +32.1R (paired +0.18R se 0.13) | no target hold +58.6R (+0.81R se 0.61, best-5 days = +61R) | BE at +1R +20.5R hold / +13.3R with 11:30 exit | bot trail 4R +13.4R.
- 10-yr check (n2372; high-vol q5 n475): all variants negative overall (-0.14..-0.28R). High vol: 3R hold +0.00R (best/tied) | 4R -0.00 | 2R -0.06 | BE -0.09 (t-1.8) | trail -0.07 | no target -0.12 | 11:30 exit -0.01.
  => KEEP his 3R bracket, held. DEAD: breakeven move, trailing, no-target, 2R for the ORB. 4R and no-target win recently but fail the 10-yr high-vol check. Coach row added.
- Weekend/Mon pre-open: no bot runs since Fri, all green. Coach stores still EMPTY (no eval days logged). Scorecard unchanged (32 trades; weak_S 13). NQ futures +~2% overnight.

24 Nov 2026 night (Tue 01:17) - PAPER GATE for tools/eval_signal.py (research/worker/signal_gate*.py; ~30 cells; total own+inherited ~705):
- The 23 Nov chat marked eval signals PAPER "until a setup passes a multi-year test". Exact signal rules (ORB30: stop = range middle, 2R, breaks 10:00-11:55, hold;
  TREND11: 0.25 ATR, 3R; no TREND against open ORB), cost 1.2 pts. NQ 2015-Jul 2025: ORB30 n2386 -0.045R t-1.7 4/11 yrs | TREND11 n1903 +0.031R t1.0 6/11.
  => NEITHER passes. PAPER label stays. Last 60d NQ=F: ORB30 +0.14R n33, TREND11 -0.04R n27 (last 20 days -0.67R n13).
- GAP SIDE (consistent in 3 data sets): ORB30 AGAINST the gap NQ -0.124R t-3.4 1/11 yrs (15-20 -0.15, 21-25 -0.09); ES 2020-24 -0.155R (2/5); NQ 60d -0.04R.
  ORB30 WITH gap NQ +0.037R 7/11 (15-20 -0.05, 21-25 +0.15); ES +0.224R t2.2 5/5 yrs; 60d +0.30R n17. TREND11 with gap NQ +0.114R t2.6 8/11 both halves, but ES only +0.08R 3/5 (not confirmed).
  (20 Nov test with HIS 40-pt cap version: no gap difference -> this holds for the mid-stop signal version only.)
- Static-floor pass sim ($600, guard, 21 days, starts every 3 days): all signals 32.3% | with-gap only 33.4% | ORB with-gap + TREND11 all 35.2% (15-20 30.6, 21-25 41.3)
  | coin-flip direction 30.3-37.2% (5 seeds). Breach 0% everywhere. => pass odds still coin-flip level; the gap filter removes a losing trade type, not a pass-odds lever.
- ADOPTED (paper): eval_forward.py account SIGG = eval_signal ORB30 only WITH the gap, $600, from 24 Nov. Backfill check 16 Sep-20 Nov: 21 trades, +$4,247, 1/5 passes
  (Topstep-style trailing rules of that tool), last trades match signal_gate. eval_signal.py itself NOT changed (his real-eval tool).
- live_scorecard.py: shadow rows without levels skipped; NQ shadow ideas scored on NQ=F as stop entries (crashed on 23 Nov rows).
- Systems 23 Nov: all runs green (1 eval_signal run cancelled = superseded by the next one). Claude bot +$3 (NVDA/CRWD newsreact, flattened 15:38, no stop moves <1R).
  Scorecard 34 trades +5.04R / -$841 planned: news 5 +3.86R | newsreact 7 +1.84R | weak_S 13 -0.40R. No tag at 20 -> no size change. Real Claude last 20d -$933.
  Shadow 56 skips +5.45R; 09:52 skips 21 +3.0R over 4 days (gap fades 23 Nov -3.3R) -> still beta, bar not met. trend_a_last_60d 22 trades -1.35R (x0.5 stays).
- Coach stores (eval days, checklist, journal, trainer, critiques) still EMPTY 5 days after the buy.

25 Nov 2026 night (Wed 01:17) - SWING DOUBLE-RUN BUG + INVERSE LEG CHECK (research/worker/inv_leg.py; 6 variants x 6 windows; total own+inherited ~740):
- BUG: 24 Nov three swing runs. 20:39 UTC run traded at 15:54 NY (S 1.49 -> target 0, covered -0.36x shorts with 'flip' ids); 20:43 run refused (same id);
  20:55 backup run (EXEC_LEFT 3) traded at 15:57 NY with S 1.59 -> INVERSE LEG -> sold 14 QQQ + 12 SPY with NEW ids ('sell'). Fixed ids only block identical orders.
  FIX swing_v3.already_traded(): any filled order with today's 'swing-YYYYMMDD-' id prefix ends the run. tests/test_swing_twin.py +4 cases; fake-broker main() run stops before trading.
- Inverse leg (S>1.5, below 20d avg, no boost -> -0.5), 50/50 QQQ+SPY daily replica: last 60d -1.56% vs -3.16% without; 6m +1.4 vs -0.3; 12m +16.2 vs +14.4;
  2003-13 Sharpe 0.96 vs 0.94 (maxDD -30.6 vs -28.0); 2014-24 1.50 vs 1.45; thresholds 1.0/2.0 and hysteresis 0.3 ~ same. => KEEP inverse leg, no hysteresis. Swing's recent losses
  come from IBS-boost dip buys (5 Nov -5.0%, 20 Nov -4.7% sleeve days), already addressed by the 23 Nov event veto.
- Scorecard 37 trades +4.88R / -$847 planned: news 5 +3.86R | newsreact 9 +2.19R | weak_S 13 -0.40R | TREND-A 3 +0.26R. No tag at 20. Real Claude 20d -$934.
  Swing total -$2,449 (~all since 29 Oct start). Shadow 67 scored +10.03R skipped; 'cap' newsreact skips +2.16R n14 over 4 days only (<10 days -> no decision).
  trend_a_last_60d 22 trades -1.35R (x0.5 stays; auto-updated by regime_score). Regime agent effect $0 over 7 days.
- Coach stores still EMPTY (no eval days, checklist, journal, trainer, notes). Paper ORB 24 Nov -$494 (6 MNQ first-bar stop).

26 Nov 2026 night (Thu 01:17, Thanksgiving) - X-MULTIPLIER LIVE CHECK (research/worker/x_effect.py; 3 cells; total own+inherited ~745):
- Systems 25 Nov: all runs green (14 Claude bot, 6 swing, tests, HQ x2, eval_signal x2, eval forward, nq_log; 1 bot run cancelled = superseded).
  Swing twin fix WORKED: 20:39 + 20:40 runs started together; one covered QQQ/SPY shorts, the other got 'client_order_id must be unique' and stopped; 20:57 backup exited in 1 s.
  Swing now 0x (QQQ 632.8 < MA200 682.5, SPY 717.1 < 730.8) = all BIL. TREND-A data: full-volume line on 23/24/25 Nov (path 1c closed).
- Claude bot 25 Nov -$17: TREND-A short TQQQ 23 sh (risk $19 = $150 x0.5 (60d<0) x X 0.25) stopped; NVDA/ORCL/MU/LRCX stop-entry shorts below day lows never filled (market reversed +1,000 NQ pts) = saved ~-3R. No stop-move lines (no trade reached +1R).
- Scorecard 42 trades +5.11R / -$843 planned: news 6 +3.86R | newsreact 11 +2.19R | weak_S 13 -0.40R (no fill since 19 Nov half-size rule) | TREND-A 4 +0.49R. No tag at 20 -> no size change.
  Real Claude 20d -$951. Shadow 81 ideas, 76 scored, skipping cost +7.36R (mostly 'cap' newsreact sympathy skips; still < 10 days of that cap -> no decision). trend_a_last_60d 23 trades -2.35R (x0.5 stays, auto).
- X CHECK (26 filled non-TREND-A trades with an X log, 9 days): X>0.35 days -0.15R avg (n11) vs X<=0.35 +0.08R (n15); X-weighted R -1.04 vs flat-X -0.19 (base-R units, ~-$130).
  => X has no live skill yet (wrong sign, tiny n). No change. Re-check at 20 days; if still wrong-signed, freeze X=0.5 for ideas (paper).
- Coach stores EMPTY again (7 days after buy). News brief: holiday plan (no Thu trade; Fri half day one try, flat 18:55 Berlin).

27 Nov 2026 night (Fri 01:17, Black Friday half day) - HALF-DAY CLOSE BUG (no research cell; total own+inherited ~745):
- FOUND before it hit: claude_bot used fixed LAST_ENTRY 15:15 / FLATTEN_AT 15:35 NY. Today closes 13:00 NY -> any Claude position
  (MOVER 9:55-11:55 slots, ideas) would have stayed open through the close into the weekend ("Market closed. Nothing to manage").
  Swing crons all start 14:00 NY+ -> swing would miss today's close. Same on Thu 24 Dec.
- FIX: claude_bot.session_times(clock) shifts both by (16:00 - Alpaca next_close): half day -> last entry 12:15, flatten 12:35 NY;
  bot.yml +cron "*/5 17 * * 4,5" (12:xx NY winter; normal days skip, >50 min left). tests/test_early_close.py 10 cases in CI (green);
  all 12 test files pass locally (test_kill_stale needs ~4 min locally: yfinance mover fetch). CHECK logs/claude_2026-11-27.md for
  "EARLY CLOSE 13:00" and a flatten at ~12:35, and one swing trading run ~12:54 NY.
- Systems 26 Nov (holiday): all runs green (bot runs found market closed). No Claude positions. Scorecard unchanged: 42 trades +5.28R / -$799 planned;
  weak_S 13 -0.40R, news 6 +4.01R, newsreact 11 +2.19R; no tag at 20 -> no size change. Real Claude 20d -$951. Swing since 3 Nov -$1,837 (rules +$799).
  trend_a_last_60d 23 trades -2.35R (TREND-A shadow-only anyway). Regime agent effect $0 over 8 days.
- Coach stores EMPTY again (8 days after the buy). News brief: half-day plan (no entry after 18:00, flat 18:55 Berlin).

29 Nov 2026 night (Sun 01:17) - ORB 30 RANGE WIDTH + ENTRY TIME (research/worker/orb_width.py, orb_time.py; ~45 cells; total own+inherited ~720 own+inh. counted loosely):
- 10-yr NQ (cap 0.0615 ATR, 3R, hold): width (range/ATR10) quintiles all days -0.17..-0.39R, no order; HIGH VOL -0.11..+0.14R, no order, halves flip. Cap binds on 99.7% of days
  (range <= cap n6) -> 'stop = whole range' case does not exist now (recent median range 192 pts vs 40 cap).
- Entry time hv: 10:05 -0.24R n148, 10:10 +0.17, 10:15-10:45 +0.24R n187, 10:45-11:30 -0.23R. Recent 60d: 10:00-10:15 -0.30R n11, 10:45+ +2.37R n7.
  Variant 'ignore breaks before T': hv T10:10 +0.001R, T10:15 +0.026R (halves -0.09/+0.11), T10:30 -0.089R; recent T10:15 +15.9R vs base +19.9R. => DEAD (post-hoc bins, no stable gain).
- => ORB 30 FILTER FAMILY CLOSED: VWAP, gap (cap version), after-crash, exits, 2nd try, width, time all dead. Do not spend more runs on ORB filters; next ORB work only = scoring his logged eval days.
- Systems: weekend, no runs since Sat 02:57 UTC (all green: bot, swing, tests, HQ, audit, ledger, eval forward). Scorecard unchanged (43 trades +5.11R / -$843 planned; no tag at 20).
  Real Claude last 20d -$951; swing since 3 Nov -$1,837. Shadow 83 scored, skipping cost +6.46R. trend_a_last_60d 22 trades -1.43R (current, TREND-A shadow-only).
- Coach stores EMPTY (10 days after the buy). Artifact tools: mcp__claude-artifacts__* do not exist in this environment -> use ArtifactData (url claude.ai/artifact/<slug>) + Artifact publish asset.
- News: Huang at 3 House panels Tue 1 Dec, testimony reported Wed 2 Dec (newsquawk). Jobs report Fri 4 Dec still 'usual date, check'.

30 Nov 2026 night (Mon 01:17) - ORB 30 ON JOBS FRIDAYS + SHADOW SKIP SPLIT (research/worker/orb_nfp.py; ~10 cells; total own+inherited ~730):
- 10-yr NQ (orb_width engine, cap 0.0615 ATR, 3R hold): all -0.263R n2372 | other Fridays -0.364R n361 | NFP Fridays -0.416R n112 (halves -0.60/-0.17)
  | high vol: NFP n24 -0.086R (halves +0.21/-0.26) vs non-NFP +0.007R n451. Opening range/ATR median 0.427 vs 0.410 (+4%); day range +4%. 12/124 NFP days no break.
  => No jobs-day skip or size cut (same as CPI/PPI 8:30 result). Fri 4 Dec 8:30 ET confirmed on bls.gov; JOLTS Tue 1 Dec 10:00 ET.
- SHADOW split (taken+skipped, scorecard R): newsreact sympathy skips n31 +0.06R (+1.7R), own/other newsreact n22 +0.12R; 'cap' skips n16 +1.3R over 5 days
  (11-19..11-25: -0.09, +1.68, +0.97, -0.40, -0.86). gapfade_S sympathy skips n5 -0.73R. => keep newsreact cap 2/day (extra slots ~0R). Closed for now.
- Systems: weekend, no runs since Sat 02:57 UTC (all green). Scorecard unchanged (43 trades +5.11R / -$843 planned; weak_S 13, newsreact 12: no tag at 20).
  Real Claude last 20d -$951; swing since 3 Nov -$1,837. X logged on 12 days (decision at 20). trend_a_last_60d 22 / -1.43R (current).
- Coach stores EMPTY (11 days after the buy). Local main branch is unrelated history; work on branch from origin/main, push night:main.

1 Dec 2026 night (Tue 01:17) - GITHUB CRON DEATH (no research cell; total own+inherited ~730):
- FOUND: GitHub fired ZERO scheduled runs since Sat 28 Nov 02:57 UTC (Mon 30 Nov: only dispatch/push runs). Workflows all 'active', repo not archived.
  Damage 30 Nov: swing missed its close (dry run 19:20 NY: should have covered -0.39x QQQ + -0.39x SPY shorts and gone 0.44x long SPY, event x0.70);
  no eval ORB/TREND phone signal (replay: ORB30 SELL 3 MNQ against the +0.74% gap, TREND1030 SELL, TREND11 BUY); no eval_forward/ledger/audit/nq_log/HQ-close runs.
  Claude bot itself OK (7 dispatches from the Claude tasks; 15:39 NY close-out run happened; 0 trades: STX/ANET stop entries never filled).
- FIX 1: disable+enable all 9 scheduled workflows via REST (re-registers crons). FIX 2 (robust, commit 'Fallback when GitHub cron dies'):
  bot.yml + eval_signal.yml also start on workflow_run of "Claude paper bot" (started by idea/regime pushes, not cron). Guard step exits in ~2 s
  outside 11:30-13:00 / 14:45-15:59 NY (swing) or 09:30-11:30 NY (signal); swing WAIT_MAX env 65 for chained runs (14:52 push -> run ends ~15:00 -> waits to 15:54).
  Double trades blocked by already_traded()+fixed order ids; double signals by gh_sent() + concurrency. Verified: chained runs fired at 00:27 UTC, guard -> go=false, all steps skipped.
  12/12 test files pass. Manually dispatched eval_forward, nq_log, ledger, audit, hq_data for 30 Nov (all green).
- CHECK TONIGHT: did crons come back on Tue 1 Dec (event=schedule runs)? Did a chained swing run trade at ~15:54 NY (go=true path, first live use)? Did eval_signal start ~10:00 NY?
- Scorecard 43 trades +5.59R / -$762 planned: news 6 +4.01R | newsreact 12 +2.49R | weak_S 13 -0.39R | TREND-A 4 +0.51R. No tag at 20 -> no size change.
  Real Claude last 20d -$951 (30 Nov $0). Shadow 101 ideas, 93 scored, skipping cost +8.80R (30 Nov sympathy skips mostly + on an up day = beta). trend_a_last_60d 22 / -1.43R (current).
  Paper ORB (his rule, 6 MNQ): 3 stops in a row since 20 Nov (-$1,482); 30 Nov break was against the gap. Regime agent effect $0 over 9 days.
- Coach stores EMPTY (12 days after the buy).

2 Dec 2026 night (Wed 01:17) - SLOT SPLIT + SELECTION CHECK (research/worker/slot_split.py; ~12 cells; total own+inherited ~742):
- CHAT 1 Dec (other session) changed: weak_S/rs shorts OFF (shadow-logged, env TAG_OFF to undo); swing judgment event overlay OFF (shadow);
  eval signals all PAPER + UNPROVEN line. Do not revert without 20+ new trades of evidence.
- CRON still dead (day 4: 0 schedule runs since 28 Nov 02:57 UTC; actor felixelalfy-cloud, repo active). Backups worked Tue 1 Dec: swing chained
  14:56 NY run waited to 15:54, covered QQQ+SPY shorts, bought 28 SPY (0.63x; QQQ below MA200 -> 0); close-out fallback dispatched Claude bot at
  15:08 NY -> AMD closed 15:35 (+$77). Evening jobs (eval_forward, nq_log, ledger, audit, hq_data) did NOT run -> dispatched by night worker 00:19 UTC, all green.
  STANDING STEP while cron is dead: night worker dispatches those 5 every night (cost-free vs a 65-min waiting runner).
- Live+shadow ideas by slot (same scorer): news family 09:5x +0.11R n41, 11:5x +0.04R n34, 14:5x +0.06R n9. TAKEN news ideas +0.28R (n21) vs SKIPPED +0.01R (n63)
  => Claude's selection adds ~0.25R/idea (keep cap + selection). Family decays: 1st half of days +0.30R, 2nd half ~0R. rs/weak_S shorts 09:5x +0.43R n8,
  11:5x +0.06 n16, 14:5x +0.08 n11 (too small to reverse the OFF decision). No change.
- Scorecard 44 trades +5.44R / -$750 planned: news 6 +3.86R | newsreact 13 +2.53R | weak_S 13 -0.40R (OFF) | TREND-A 4 +0.49R. No tag at 20.
  Real Claude last 20d -$1,091 (1 Dec +$77). Shadow 101 scored +8.54R. trend_a_last_60d 23 / -2.35R (updated by eval_forward 00:20 UTC). Regime effect $0 over 10 days.
  Paper ORB (his rule, 6 MNQ): 4 stops in a row since 20 Nov (-$1,976), 1 Dec long stopped then NQ +1.5%. 0.6^4 = 13% -> normal.
- Coach stores EMPTY (13 days after the buy). Next FOMC Wed 9 Dec 14:00 NY (TREND-A off rule; it is shadow-only anyway).

3 Dec 2026 night (Thu 01:17) - ORB 30 ON FED DAYS + CARRY-IN TEST (research/worker/orb_fomc.py; ~7 cells; total own+inherited ~749):
- CRON is BACK but ~16-22 h LATE: on 2 Dec GitHub fired the 1 Dec schedules (swing 10:22-11:00 NY -> "too early, skip"; eval_forward 12:00 NY,
  ledger 12:53, audit 13:14 NY = before the close). Harmless (swing/eval_signal check the clock) but evening jobs score half days ->
  night worker dispatched eval_forward/nq_log/ledger/audit/hq_data again at 00:20 UTC (all green). Chained swing 14:55 NY run: HOLD (QQQ 0, SPY 0.63x).
- 2 Dec false halt: bot read -$6,539 at 09:56 (stale carried-in AMD) and flattened; day session fixed claude_bot.py at 10:09 (commit 0f85ae3) but no test.
  ADDED tests/test_carry_in.py (3 cases: sold-at-close not carried / really held counted + closed at ~0 P&L / nothing) + CI. 13/13 test files pass.
  Small open race: a carried-in position closed at the start of a run counts 0 cash until Alpaca reports the fill -> could read as a loss in that run.
- ORB 30 on FED DAYS (10-yr NQ, orb_width engine, 40-pt cap, 3R): FOMC day -0.513R n73 (halves -0.57/-0.44, t-2.8 vs 0) vs other days -0.261R;
  day before -0.09R n68, day after -0.23R n70; high-vol FOMC n17 -0.13R vs hv all +0.00R. Morning (9:30-11:30) range/ATR 0.53 vs 0.66.
  Diff vs other days ~-0.25R (t ~-1.4) -> weak, same sign as TREND-A Fed rule. => coach: skip or half size on Wed 9 Dec. No code change (his rule).
- Scorecard 46 trades +5.27R / -$805 planned: news 7 +3.17R | newsreact 14 +3.04R | weak_S 13 -0.40R (OFF) | TREND-A 4 +0.49R. No tag at 20 -> no size change.
  2 Dec: NVDA news short -0.69R, F newsreact short +0.51R. Real Claude last 20d -$559. Swing last 20 trading days -$2,732 (to 1 Dec).
  Shadow 101 scored +8.54R. Skips "left to mover rule" (MOVER is shadow-only!) n6 = -0.90R (saved money; idea agent's habit, outside repo).
  X logged 14 days (decision at 20). trend_a_last_60d updated by eval_forward (dispatched).
- Paper ORB (his rule): 5 stops in a row 20 Nov-2 Dec = -$2,388 at 5-6 MNQ -> at that size his real eval would be BREACHED; at 3 MNQ ~$806 room.
  He logged NOTHING (14 days after the buy) -> coach row + message: check balance, size from room.

4 Dec 2026 night (Fri 01:17) - SCORECARD + ORB STOP WIDTH
- Systems 3 Dec: all runs green (1 eval_signal cancelled = superseded); scheduled evening jobs on time. Claude bot flattened IBM/PANW 15:35, no positions; no winner reached +1R (no stop moves). Day -$26.
- Scorecard 49 trades +5.05R / -$905 planned: news 7 +3.17R | newsreact 17 +2.82R | weak_S 13 -0.40R (off) | TREND-A 4 +0.49R (shadow) | gapfade/event/rs small.
  Real Claude last 20d -$499. Swing live last 20 rows -$3,184 (rules much better; gap = known bugs 4/20/23 Nov, 1 Dec cron). trend_a_last_60d 23 trades -0.76R (current, by regime_score.py).
- Shadow 113 scored +9.60R; news-family skips 71 ~0.00R (early +0.06, late -0.03) vs taken 26 +0.21R -> selection still adds; cap stays. rs skips early +0.56R n8 (old, before weak_S off).
- Regime agent 12 days, effect $0. TREND-A rule 3 Dec LONG +$442 (shadow only).
- ORB stop width (his rule, NQ=F 5m 24 Sep-3 Dec, 50 days): see usefulness log. Paper ORB account: 6 stops in a row (20 Nov-3 Dec), consistent with 35% win rate.
- Coach stores (eval days/check/journal/replay/notes) EMPTY. News brief + events refreshed (jobs 4 Dec forecast ~80-90k/4.1%, Fed hike ~94% priced, CPI Thu 10 Dec per calendars).

5 Dec 2026 night (Sat 01:17) - FIRST REAL EVAL DATA + SIZE-FOR-TIME SIM (research/worker/eval_size_now.py; ~13 cells; total own+inherited ~775):
- Systems 4 Dec: all runs green. Cron late AGAIN for evening jobs: eval_forward (21:40), ledger (22:50), audit (23:15 UTC) had not fired by 00:17 UTC;
  4 Dec 10:48-11:32 UTC fires were stale. Dispatched all 3 manually (green). nq_log fired 6.5 h late. Keep checking created_at vs cron.
- Claude bot 4 Dec: AMD short -0.59R, AVGO short +0.51R (best +0.56R, no +1R -> no stop moves), flattened 15:39, day -$61, no positions.
- Scorecard 51 trades +5.07R / -$942 planned: news 7 +3.17R | newsreact 19 +2.85R | weak_S 13 -0.40R (off) | TREND-A 4 +0.49R (shadow).
  Real Claude last 20d -$561. Swing live last 20 rows (to 3 Dec) -$3,248. trend_a_last_60d 23 / -0.76R (regime_score 00:18 UTC). Regime 13 days, effect $0.
  Shadow 121 scored +8.24R; 4 Dec skipped no-news longs SNOW/INTU = -1R stops (good skips). No tag at 20 -> no size change.
- HIS REAL EVAL (eval/days, logged 5 Dec 00:35): TWO accounts. eval-x757 $48,138 (room $138; 18 trades, early morning, added to losing short, 25 MNQ).
  eval-x758 $50,192 (+$192, room $2,192, need $2,808). Paper ORB rule: 7 signal-stops in a row (20 Nov-4 Dec); paper ORB acct room $19.
- SIM (his ORB rule, NQ=F last 50 days: 40 trades, 80% of days, +0.36R, win 35%; plus mean forced to 0R), 10 trading days left, static floor:
  758: 3 MNQ pass 6.6% / breach 0.9% (no-edge 2.2/5.0) | 4: 16.8/4.3 (7.7/13.7) | 6: 37.4/13.6 (23.1/29.2) | 8: 50/23 (33/42) | 10: 54/34 (38/46) | 12: 60/35 (37/58).
  757: 1 MNQ pass 0%. => with a time limit, 2-3 MNQ cannot pass; coach says 6 MNQ on 758, leave 757. (Fail by time = same as breach.)

6 Dec 2026 night (Sun 01:17) - SIZE POLICY FOR 758 (research/worker/eval_plan_758.py; ~10 cells; total own+inherited ~785):
- Systems: no runs Sat (weekend). Fri 4 Dec evening jobs fired by schedule ~6 h late (03:02-04:21 UTC) but done. equity_daily.csv lacked 4 Dec:
  Alpaca daily bar not ready at ledger time; re-dispatched ledger 00:19 UTC -> 4 Dec row present (-$349 acct). Re-dispatched audit. Small: ledger may miss
  Friday rows until the next run; harmless (next run rewrites the whole file).
- Swing Fri 4 Dec: sold 28 SPY at close, bought 227 BIL (flat to cash). No Claude positions (flattened 15:39 Fri).
- Scorecard unchanged (no new trades): 51 trades +5.07R / -$942 planned; newsreact 19 (1 to the 20 check); real Claude last 20d -$561. Shadow 121 +8.24R.
  Regime 13 days, effect $0. trend_a_last_60d 23 / -0.76R (from 5 Dec; no new day).
- Eval data: unchanged since 5 Dec (757 $48,138 room $138; 758 $50,192 room $2,192). No coach notes/journal/replay.
- SIM 758 (ORB rule last 50 days +0.36R, 10 days, Fed day R-0.25): fixed 6 MNQ pass 36.2% / breach 16.8% (no-edge 20.4/35.6) | skip Fed 32.9/12.4 |
  half on Fed 36.3/15.2 | fixed 8: 46.6/26.1 (33.0/45.5) | room-capped adaptive (k 0.35-0.5): ~8%/0-5% | size from need (2 or 3 wins): 8.4% / 1.2% |
  fixed 6 then need-based last 4 days 21.9%. => with a time limit: FIXED size, never shrink mid-run; half (not skip) on Fed day. Coach updated.

7 Dec 2026 night (Mon 01:17) - ORB RULE ON ITS LAST 20 DAYS (research/worker/orb_recent_window.py; ~8 cells; total own+inherited ~793):
- Systems: weekend, no runs since Sat 00:23 UTC (all green). No Claude/swing positions (swing in BIL since Fri close). Scorecard unchanged: 51 trades +5.07R;
  newsreact 19 (1 to the 20 check). Real last 20 trading days (6 Nov-4 Dec): Claude bot -$646, swing -$663, account -$1,309. Regime 13 days effect $0.
  trend_a_last_60d 23 / -0.76R (5 Dec, no new day). Shadow 121 scored +8.24R.
- Eval data unchanged since 5 Dec (757 $48,138; 758 $50,192). No coach notes/journal/replay/check. Window end NOT confirmable on the web
  (30 days; start = purchase or first trade not stated) -> keep ~18 Dec as last day.
- ORB 30 (his rule) NQ=F 5m 28 Sep-4 Dec: last 10d 0/7 (-7.2R) | last 20d 15 trades +0.04R (win 27%) | before n24 +0.63R | 49d +0.40R.
  Bootstrap: 22% chance of a last-20 this bad from the 49d distribution -> not proof of a break. 758 sim (Fed half): 6 MNQ 37/14 (49d) vs 19/26 (last20) vs 20/33 (no edge);
  4 MNQ 17/4 vs 6/9; 8 MNQ 46/23 vs 25/38. => under HIS recent view the edge is ~0; size advice unchanged (fixed, decide once), odds told honestly. Coach row.
- News: NQ fut +0.5% Sun night 27,068, BTC +8% ~$46.5k, KOSPI -5% Fri; 23-hour US stock trading starts Sun night.

8 Dec 2026 night (Tue 01:17) - NEW SYSTEM CHECK + CRON FALLBACK (research/worker/mrd_recent.py; ~14 cells; total own+inherited ~807):
- CHAT 7 Dec (Felix: bot "near useless"): Claude paper bot + Swing v3 workflows DISABLED; 7 Dec = "anything goes" brute-force day (tools/bf_live.py,
  17 intraday strategies, 33 round trips, -$788; BIL liquidated). From 8 Dec: bf_live runs ONLY 'mrd' (research/brute/live_tomorrow.json):
  QQQ/SMH/XLK, buy ~15:50 NY if IBS<0.3 or (RSI2<20 & >SMA200), exit next day 15:50 unless signal repeats, 1/3 of a VIRTUAL $50k per ETF
  (state/bf_ledger.json, baseline = real equity at first run). Brute force: 903 variants, 33 'robust' vs ~23 expected by luck; intraday failed OOS.
- CRON DEAD again Mon 7 Dec (0 schedule runs since Sat 04:21 UTC) -> no eval_signal (it was chained to the now-disabled Claude bot), no evening jobs.
  FIX: bf_live + eval_signal also start on push of ideas/risk_x.json (Claude's 09:52/11:52/14:52 NY idea pushes); guards 14:40-15:55 / 09:30-11:30 NY;
  bf_live dispatches nq_log/hq_data/eval_forward/ledger after its run; backup cron 20:42 UTC; manual dispatch default = live_tomorrow (was the
  liquidating 7 Dec config). Crons re-registered (disable/enable). Verified: real push -> both workflows started, guards skipped (00:27 UTC);
  2 dry dispatches of bf_live with the new config ran clean (virtual 50,000 = real $94,790, no positions).
- FIX bf_live report: MRD holds overnight, so 'round trips' never counted it (ledger days/realized would stay $0). Day P&L now = close equity -
  previous close equity. tests/test_bf_ledger.py (6 cases) + CI. All 14 test files pass locally.
- MRD on RECENT data (yfinance daily, same engine as bf.py port): last 20d +2.0% (basket B&H -5.0%) | 40d -9.1% (-21.8%) | 60d -7.7% (-17.2%) |
  120d -5.3% (-19.6%) | 250d +14.9% (+9.3%). Rolling 60d negative 16% of the time; now -7.7% = worse than the 10th pct (-1.5%). By ETF 60d:
  QQQ +2.4%, SMH -15.4%, XLK -9.9%. Market: QQQ 644 vs SMA200 684, SMH 423 vs 527 (deep downtrend), 20d stdev SMH 5.6%/day.
  Loss cuts tested (all rejected, Felix's asymmetry rule): below SMA200 x0.5/x0 -> last60 worse (-7.8/-8.4%); below SMA50 x0.5 -> last60 -5.7%
  but CAGR 23->16%; vol-target slots (1-2.5%/day) -> Sharpe same 1.31-1.34, maxDD -19 -> -9..-17%, but top-10 days shrink as much as bottom-10
  (32.9 vs -30.6 at 1%; base 78.4 vs -55.1) = plain de-leveraging, not asymmetric. => NO CHANGE. Judge MRD live after 20 trading days.
- Claude bot final scorecard (off): 51 trades +5.07R planned; real last 20d -$568. 7 Dec ideas (not traded) ~-0.2R. Eval data unchanged since 5 Dec.
- Paper ORB account: attempt #3 day 8/10 -$1,978 (7 stops since 20 Nov). Virtual Claude NQ acct 7 Dec trend short -$159.

9 Dec 2026 night (Wed 01:17) - MRD DAY 1 + PATH F (research/worker/mrd_trainselect.py; 42 cells; total own+inherited ~849):
- Systems 8 Dec: all runs green. bf_live started by the 09:55 NY push and waited to 15:50: "MRD QQQ IBS 0.71 RSI2 41 / SMH 0.33 13 / XLK 0.67 45 -> no",
  no fills, ledger day 0. Evening jobs started by bf_live (21:02 UTC). One manual bf_live dispatch 20:25 UTC cancelled (harmless). Cron 00:01 hq_data fired.
  eval_signal ran (09:55 push) but is log-only ("logged only (not pushed)": TREND1030 none, ORB30 SELL, TREND11 SELL) - state file not updated (by design?).
- PATH B (1 day): live IBS/RSI2 vs yfinance daily: QQQ 0.71/0.70, SMH 0.33/0.35, XLK 0.67/0.68, RSI2 identical. OK; keep checking near 0.30.
- PATH C DONE: hq_export.py status.csv + mrd_equity/mrd_last_day/mrd_today/mrd_total/mrd_days/mrd_open; positions.csv adds "MRD <sym> (since ..)" rows.
  Checked twice (real ledger + fake open SMH). Commit 014924a. Old Claude status columns still there (stale 4 Dec; bot off).
- PATH F DONE: grid IBS {.15..0.4} x RSI2 {0,5..30}, select on 2006-2016, test 2017-2026, cost 2bp/side, 1/3 per ETF, close-to-close:
  train-picked (0.25/20) TEST Sharpe 1.43 vs live (0.3/20) 1.41; live params rank 17/42 on train; ALL 42 cells TEST Sharpe > 0.8 (median 1.33; basket B&H 0.93).
  => edge is broad, not a selection artefact. Last 60d: 0.25 -3.6% vs 0.3 -6.6% (basket -12.9%) = less exposure, not a better rule -> NO CHANGE.
- ORB his rule (orb_recent_window.py): 8 Dec short stopped. Since 20 Nov every trade a stop. last20 n15 -0.23R (was +0.04R), 50d +0.30R; P(this bad)=17%.
  758 sim 6 MNQ: 32/16 (50d) vs 9/39 (last20) vs 17/31 (no edge). Coach: Fed day 3 MNQ; fixed size; 4 MNQ if breach risk too high.
- Eval data unchanged since 4 Dec (5 trading days unlogged). Coach notes/journal/replay/check empty. Claude bot + swing off (no scorecard change).

10 Dec 2026 night (Thu 01:17) - HALF-DAY FIX (path D) + CPI-DAY CORRECTION (research/worker/orb_recent_7d.py; ~4 cells; total own+inherited ~853):
- Systems 9 Dec: all runs green (bf_live via 09:55/11:56/14:55 NY pushes; evening jobs started by bf_live 21:02 UTC; Bot audit only the stale 07:39 UTC run).
  MRD 15:50: QQQ IBS 0.50 RSI2 37 / SMH 0.52 40 / XLK 0.49 39, all <SMA200 -> no trade. Ledger 3 days, $0, no positions. Claude bot + swing still off.
- Scorecard unchanged (51 trades +5.07R; Claude real last 20d -$1,131). SHADOW: 7-9 Dec ideas -9.2R (8-9 Dec 18/23 red, 6 stops) -> total +8.24R -> -1.00R.
  Mostly "sector sympathy, no own news" newsreact. Bot off -> no decision; if revived, own-news only. Regime: 16 days, effect +$750 (one TREND-A veto), too early.
- PATH D DONE: bf_live.close_shift(clock) + hm_close(): times >= 15:00 (MRD 15:50, last entry, flatten, 16:02 end) move earlier by (16:00 - Alpaca next_close).
  Workflow: half-day window 11:40-12:55 NY + crons 17:35/17:42 UTC on 24 Dec; evening jobs from 13:00 on half days. tests/test_bf_early_close.py (14 cases, CI green);
  real dry dispatch on Alpaca (market closed, shift 0) ran clean. Commit d12c63f. VERIFY 24 Dec: log line "EARLY CLOSE today ... MRD at 12:50".
- ORB his rule: 9 Dec (Fed) short stopped -> 9 stops in a row since 20 Nov; last20 -0.23R, 50d +0.26R, P=18%. 758 sim with 7 days left (balance unknown, assumed $50,192):
  6 MNQ 22/12 (50d) vs 7/25 (last20) vs 13/23 (no edge); 8 MNQ 35/20 vs 13/38.
- CORRECTION: 9 Dec brief said "CPI: half size, ORB weaker on data days" - contradicts own tests (8:30 days nocap +0.07R 7/11; NFP no cut; news830). Brief + coach now: fixed size on CPI.
- Eval data unchanged since 4 Dec (6 trading days). Coach notes/journal/replay/check empty. Overnight: Fed hiked to 4.00-4.25% (2 more 2027 dots), AVGO beat -> NQ ~26,980 (+1%).

11 Dec 2026 night (Fri 01:17) - GITHUB ACTIONS DOWN (BILLING) + ORB STOP CAP BY REGIME (research/worker/orb_cap_regime.py; 12 cells; total own+inherited ~865):
- SYSTEMS BROKEN: every GitHub job since 10 Dec 05:12 UTC failed in 3 s with 0 steps; annotation: "job was not started because recent account payments
  have failed or your spending limit needs to be increased". Repo still private (a 10 Dec chat moved the ntfy topic to a secret "repo going public").
  Minutes 7-10 Dec: bf_live ~549 (7 Dec dispatch 341; push-started runs ~67/day), eval_signal ~342 (~100/day WAITING for a log-only result, + one 140-min
  late cron). Private free tier = 2,000 min/month. No code change (cannot verify any workflow change with a real run while Actions is down). Felix decides:
  public repo (no keys found by a tree grep) or spending limit. If it stays private: cut eval_signal waiting (LIVE_SETUPS empty -> replay once at 11:35 NY).
- MISSED: MRD buy signal Thu 10 Dec 15:50 NY: QQQ IBS 0.06 / SMH 0.12 / XLK 0.05 (yfinance 5m to 15:45) -> should have bought all 3 at ~635.1/418.1/155.2
  (closes 632.4/413.5/154.3). Ledger stuck at 2 days. Score the missed trade on Fri close next run (shadow only).
- Market 10 Dec: NQ -3.9% (25,824, at the low), QQQ -3.2%, SMH -5.1%, VIX 26.2, BTC -7%: sticky core CPI + hawkish Fed + datacenter build-out halted.
- ORB his rule: 10 Dec with-gap short? stopped -> 10 stops in a row since 20 Nov; last20 n15 -0.50R (P=7%), 50d +0.26R. 758 est. ~$48,940 if 6/3/6 MNQ
  on 8/9/10 Dec (unlogged since 4 Dec) -> room ~$940, need ~$4,060, 6 days: 6 MNQ pass ~5% (50d) / 0.3% (last20); 10 MNQ one shot 14% / 2%.
- STOP CAP BY REGIME (vol-scaled cap k x ATR10, 3R, cost 1.2): 10-yr all k .0615 -0.26R | .09 -0.17 | .123 -0.11 | .18 -0.04 (all negative, 1-5/11 yrs).
  ATR% top quintile (>=2.0%, now 1.9%) n460: +0.01 | -0.04 | -0.08 | -0.06; top decile -0.03 | -0.03 | -0.11 | -0.10. Recent 32 trades (15 Oct-10 Dec):
  +0.34 | +0.19 | +0.48 | +0.49; last 15: -0.50 | -0.30 | +0.05 | +0.28 (wide caps won 17 Nov + 10 Dec as +3R). => recent wide-stop edge = 2-3 days;
  matching long-run regime says ~0 for all widths. KEEP 40 pts. Stop-width family CLOSED (fixed and vol-scaled).
- Scorecard: no Claude/swing trades (both off). Shadow 165 scored -0.30R (10 Dec +1.0R: shorts green on the -3.9% day). Coach stores empty (no eval log since 4 Dec).

12 Dec 2026 night (Sat 01:17) - GITHUB BACK + ORB STREAK PERSISTENCE / FADE (research/worker/orb_streak_fade.py; ~12 cells; total own+inherited ~877):
- Systems: Actions back since 11 Dec 11:23 UTC (repo now PUBLIC); every run since green (Bot tests, HQ data 21:02, bf_live push runs, ledger, eval forward, nq_log, audit).
  bf_live 11 Dec: fresh 50k ledger on new Alpaca acct <paper acct id removed>; MRD QQQ/SMH/XLK IBS 0.66/0.82/0.71 -> no; TOM GLD not month-end. regime_score.json current (21:02 UTC).
- PATH 0a DONE: missed 10 Dec MRD buy, 15:45 Thu -> 15:45 Fri: QQQ +0.85%, SMH +2.07%, XLK +0.65% -> ~+1.19% x 50k = ~+$595 (~+$575 after costs). Shadow only.
- Scorecard: Claude bot off (real last 20d -$370). Swing off. Shadow 174 scored -2.78R (11 Dec ~-2.5R: oil-theme shorts + dip-buys). No tag decision (bots off).
- ORB his rule: 11 Dec with-gap long stopped -> 11 stops in a row; last20 n15 -0.76R (P 1.5%), 50d +0.27R.
- NEW CELL (10-yr NQ 2015-Jul 2025, 2,306 ORB trades; recent 60d): PERSISTENCE: after trailing-15 <= -4/-6/-8R next trade +0.12/+0.26/+0.46R (all -0.01R),
  -6R bucket positive 10/11 yrs (halves +0.44/+0.19); after >= 8 losses in a row +0.55R (n44). FADE (opposite side, 40-pt stop): 10-yr 1R/2R/3R -0.03/-0.04/-0.02,
  after bad runs -0.15..-0.41R; recent last 15 fade +0.17..+0.30R (= mirror of the streak, n15). => NO pause, NO flip, NO streak rule. Streak family CLOSED.
  (No size-up after losses either: earlier sims say fixed size; overlapping windows, ~25-64 episodes.)
- Eval: no new eval/days since 4 Dec; est. 758 ~$48,450 if 6/3/6/6 MNQ on 8-11 Dec (room ~$450). Coach: log balance, max 5 MNQ or practice size.
- Data: rebuilt /home/claude/data/nq5_rth.parquet from HF (container was fresh). Next week: Oracle Mon AMC, PPI Tue, retail sales Wed, ECB/BoE + Micron Thu, quad witching Fri.

## 2a. Open paths (ranked, 12 Dec) - NEW SYSTEM
0. DONE 12 Dec: Actions back (public repo). Keep checking each night that bf_live + evening jobs ran (public = free minutes).
0a. DONE 12 Dec: missed MRD buy ~+$575.
0b. GLD TOM sleeve: verify first buy Thu 31 Dec 15:50 NY and sell on the 3rd trading day of Jan (log "TOM GLD: last trading day of month=True").
0d. SMALL BUG: running tests/ locally appends 16 lines to the real logs/bf_live/<today>.log (a test calls bf_live with the real log path). Point tests at a temp log dir.
0c. 758 balance: unknown since 4 Dec; each night read eval/days; if room < $1,000 say so.
A. Verify Tue 8 Dec: bf_live started by the 14:52 NY push (or cron), "MRD <sym>: IBS .. RSI2 .." lines at 15:50, ledger days/equity_close written,
   evening jobs started by bf_live. Wed: eval_signal started by the 09:52 push and sent the ORB push.
B. Live IBS (IEX 5-min range + last trade) vs SIP daily IBS: compare the logged MRD values with yfinance daily bars each night; flag mismatched signals.
C. DONE 9 Dec (status/positions). Next: ask Felix whether the HQ page should chart mrd daily P&L (daily.csv is still the old Claude bot).
D. DONE 10 Dec (commit d12c63f): half-day shift. Verify on 24 Dec log (MRD at 12:50, evening jobs after 13:00).
E. MRD 20-day live verdict (~6 Jan): vs same-rule backtest on the same days (execution gap) and vs basket B&H.
F. DONE 9 Dec: train-only selection gives the same test Sharpe (1.43 vs 1.41); closed.
G. DONE 9 Dec: eval_signal log-only since 1 Dec by design (LIVE_SETUPS empty); 8 Dec coach row corrected.

## 2. Open paths (ranked, 2 Dec)
00. DONE 4 Dec: cron fires on time again (3 Dec evening jobs ran by schedule). Old: GitHub cron back since 2 Dec but fired ~16-22 h late (stale schedules): keep dispatching eval_forward/nq_log/ledger/audit/hq_data nightly until schedule runs fire on time again (check created_at vs cron).
00a. HIS REAL EVAL now logged (2 accounts): each night read eval/days, compute room + days left; re-run eval_size_now.py with new balances. Confirm window end date (assumed ~19 Dec).
00b. Wed 9 Dec FOMC: coach now says HALF size (3 MNQ), not skip (eval_plan_758.py: skip costs ~3 pts pass). Score the paper ORB that day. Thu 10 CPI, Fri 11 shutdown deadline.
00-old. GitHub cron DEAD day 4 (2 Dec): night worker dispatches eval_forward/nq_log/ledger/audit/hq_data nightly; check chained swing + close-out each day. Ask Felix to check GitHub Settings > Billing/Actions if still dead by Fri. Old: confirm schedules fire again; confirm chained swing trades ~15:54 NY and eval_signal starts ~10:00 NY via workflow_run. If cron stays dead 2+ days: also chain eval_forward/ledger/audit/hq_data (or ask Felix for a Claude task that dispatches them).
0. Half-day: 27 Nov verified (no positions; swing 12:46 run). 28 Nov: runs wait up to 60 min for the 12:35 close-out. Re-check on 24 Dec.
0b. MOVER rule (new 27 Nov): first live [mover] rows in logs/trades.csv; judge at 20 trades vs backtest +0.087R.
1. Live scorecard nightly (python3 tools/live_scorecard.py): first size decision when weak_S reaches 20 live trades (~2 weeks at current pace).
1b. Shadow: 09:52 skips -> decide when they cover >= 10 days (8 now). News cap: sympathy skips ~0R (n31) -> cap stays; re-check at 10 cap days.
1c. X multiplier: re-run research/worker/x_effect.py at 20 logged days; freeze X=0.5 for ideas if still wrong-signed.
2. weak_S time split: replica 09:55 +0.22R vs 11:55 -0.03R (60 days), live says opposite -> decide at 20+ live trades per time slot.
3. Winner rule: re-measure on real fills after 10+ trades that reached +1R (real stop-move lines in logs).
4. IPO days 3-5 (Anthropic from 21 Nov): day-1 close -> day-5 close median +4% but std 23% -> no setup, just watch; test a day-3 opening-range rule if n grows.
5. Swing: forward-track vs backtest weekly (replica inv_leg.py: last 60d -1.6% vs live ~-3.6% of sleeve; gap = execution/event-risk layer?). Verify 25 Nov log shows only ONE trading run.
6a. SIGG forward account (eval_signal ORB30 with-gap only): judge at 20 trades vs ORB/ORBG; if >= 0R and the PAPER gate still applies, propose lifting PAPER for with-gap ORB30 only.
6. HIS REAL EVAL (Day 1 = 20 Nov; exits tested 23 Nov = keep 3R bracket): score each logged day vs the ORB paper account; re-run orb_eval_size.py with his actual MNQ count.
6b. ORBG (gap-only ORB) forward account vs ORB: judge at 20 trades each; 10-yr check says no difference with the 40-pt cap.
6c. Eval: bold paper variants v4b/v4p -> score at end of attempt.
7. Re-test PM13:30 in May 2027.
## 3. Forward / scoring
Plan forward (no trading 7-8 Nov weekend; attempt #1 from 5 Nov): after 6 Nov  v1 -$1,128 (ORB skipped 5 Nov: 426-pt stop; TREND11 -517, -611) | v2 -$109 (TREND-A +1,019; TREND11 -517, -611).
Claude bot: total -$428 (6 Nov -$85: ABNB gapfade_S -$78, ISRG weak_S ~-$7). Swing total -$2,316.
event_risk calls: 6 Nov 0.2 'down' -> no policy hit -> OK. 9 Nov 0.25 (CPI) -> CPI hot but NQ range normal (574 pts) -> OK. 10 Nov 0.35 (CoreWeave AMC, NVDA probe) -> NQ +~1% overnight -> too cautious (swing at x0.65). Running 2/3 (judge after 10+ days). X calls: 0.25 all day 6 Nov (no score yet; need rule for scoring X).

## 4. Usefulness log
- 2026-12-12 (Sat): systems back (GitHub running since Fri, all green; MRD no signal Fri; missed Thu buy scored ~+$575). ACTIONABLE (stop a dead path): ORB streak test 10 yrs -> after bad runs the next trades are BETTER (+0.26R, 10/11 yrs), fading is worse (-0.15R) -> no pause/flip; 758 room est. ~$450 -> coach max 5 MNQ. Weekly news brief + events. Changed approach: none needed.
- 2026-12-11 (Fri): FOUND: all GitHub jobs stopped 10 Dec 05:12 UTC (billing/spending limit) -> MRD missed its first buy (IBS 0.05-0.12 Thu), no HQ data/logs; cannot fix (his account) -> told him + minute math (eval_signal ~100 min/day log-only). ACTIONABLE (stop a dead path): ORB stop width vol-scaled 10 yrs in a high-vol regime = ~0R for all widths -> keep 40 pts, family closed. 758 est. room ~$940 -> coach. Changed approach: none needed.
- 2026-12-10 (Thu): systems green; MRD day 2 no signal. ACTIONABLE: fixed 24 Dec half-day miss in the MRD system (+14 tests, dry run); corrected last night's wrong "half size on CPI" brief row (own 10-yr tests say no cut); 758 7-day odds into coach. Shadow ideas -9R in 3 days (bot off, no action). Changed approach: none needed.
- 2026-12-09 (Wed): systems green; MRD day 1 ran clean (no signal), live IBS = daily bars. ACTIONABLE: HQ now shows the MRD system (commit 014924a); Path F closed (train-only params give same test Sharpe 1.43 vs 1.41 -> no change); ORB rule last20 now -0.23R (8 stops in a row) -> coach rows: Fed day 3 MNQ, fixed size, log balance. Found: eval_signal is log-only (no phone push) -> open path G.
- 2026-12-08 (Tue): FOUND + FIXED: cron dead Mon 7 Dec + Claude bot disabled -> the new MRD system and his ORB phone signal would not have started today; push-triggered fallback + evening-job chain, verified with a real push and 2 dry runs. Fixed MRD P&L reporting (+test). ACTIONABLE: MRD recent check (60d -7.7% vs basket -17%) -> no change (loss cuts = de-leveraging, not asymmetric). Changed approach: audited the brand-new system before its first day.
- 2026-12-07 (Mon): weekend, systems green. ACTIONABLE: his ORB rule on its own last 20 days = ~0R (0/7 last 10 days) -> 758 odds at 6 MNQ are ~19-37% pass / 14-26% breach, not 36/14; advice stays fixed size. Coach + Monday brief + events. No bot change (no new trades). Changed approach: none needed.
- 2026-12-06 (Sun): weekend, systems OK (late Fri crons done; fixed missing 4 Dec equity row by re-dispatch). ACTIONABLE: size-policy sim for 758 -> keep a FIXED size (6, or 8 for more pass/more breach); shrinking after losses/wins cuts pass 36% -> ~8%; Fed day half size instead of skip (36% vs 33%). Coach + Monday news brief (Fed/CPI/Broadcom/shutdown week). No bot change (no new trades). Changed approach: none needed.
- 2026-12-05 (Sat): ACTIONABLE: first real eval data -> 757 room $138 (effectively lost, rule breaks: 25 MNQ, early hours, adding to loser); 758 +$192: time-limited sim says 2-3 MNQ passes only ~2-7% -> coach 6 MNQ (pass 23-37%, breach 14-28%). Evening crons late again -> 3 jobs dispatched. No tag at 20. Changed approach: none needed.
- 2026-12-04 (Fri): systems green; cron fires ON TIME again (eval_forward 21:10, ledger 21:51, audit 22:06 UTC) -> no manual dispatch needed; path 00 closed. ACTIONABLE (stop a dead path): ORB stop-width test last 50 days (orb_stopw_recent.py): cap40 +0.36R n40 | cap80 +0.47R | cap120 +0.20R | mid +0.17R | full +0.08R; cap80 failed 10-yr (0/11 yrs) -> keep 40-pt; 6-loss streak = normal. Scorecard 49 trades +5.05R, newsreact 17 (no tag at 20) -> no size change. Coach stores still empty -> room alarm repeated (3 MNQ ~$510 room). Changed approach: none needed (last 2 runs actionable).
- 2026-12-03 (Thu): cron back but ~19 h late (stale fires) -> evening jobs re-dispatched, all green. ACTIONABLE: (1) test for the 2 Dec false-halt fix (13/13 pass); (2) Fed-day ORB check 10 yrs = -0.51R vs -0.26R -> skip/half on 9 Dec; (3) room alarm: his rule lost 5 in a row = -$2,388 at 6 MNQ (breach) -> message to check balance. No tag at 20 -> no size change. Changed approach vs 1-2 Dec (systems): research cell on his next event + eval-room math.
- 2026-12-02 (Wed): cron still dead (day 4) -> backups verified on real logs (swing traded, close-out flattened AMD); dispatched the 5 missing evening jobs, all green. ACTIONABLE (small): selection check = taken news ideas +0.28R vs skipped +0.01R -> keep selection/cap; no slot rule. No tag at 20. Coach + news brief (Buffett died; Huang week; FOMC 9 Dec added). Changed approach: tested Claude's choice skill (taken vs skipped) instead of rule filters.
- 2026-12-01 (Tue): FOUND + FIXED: GitHub cron dead since 28 Nov (Mon: swing missed its close = still short QQQ+SPY instead of 0.44x long SPY; no eval phone signal). Re-registered schedules + backup trigger chain (swing/eval signal start after each Claude-bot run), verified + 12/12 tests. Scorecard: no tag at 20 -> no size change. Changed approach: checked WHICH runs happened, not only that runs were green.
- 2026-11-30 (Mon): systems green (weekend). ACTIONABLE (small): jobs-Friday ORB check 10 yrs = no skip/size cut -> Friday plan row; sympathy skips ~0R -> news cap stays. Coach + news brief (gap up ~+0.7%: only upside break) + events (JOLTS added, jobs date confirmed). No bot change (no tag at 20; weekend = no new trades).
- 2026-11-29 (Sun): systems green (weekend). ACTIONABLE (stop a dead path): ORB 30 range-width and early-break filters tested 10 yrs + 60 days = no stable gain -> no filter; whole ORB filter family closed. Coach row + Monday plan (Huang hearings Tue-Wed, jobs Fri). No bot change (no tag at 20). Changed approach vs 27-28 Nov (systems fixes): research cell on his real rule.
- 2026-11-28 (Sat): systems all green (27 Nov half day: 0 Claude trades, NVDA entry cancelled; swing 12:46 NY run OK). ACTIONABLE: found a hole in the half-day fix - GitHub ran 11:57 then 14:47 NY, no run near 12:35 -> runs now wait up to 60 min for the half-day close-out (job timeout 75), 2 new tests, 12/12 test files pass; scorecard scores half days to 12:35. Scorecard: 43 trades +5.11R / -$843 planned; real Claude last 20d -$951; swing since 3 Nov -$1,837 (rules +$799). No tag at 20 (weak_S 13, newsreact 12) -> no size change. ORB30 his rule NQ last 39d +0.61R (last 20 +0.57R), 2/2 losses since 20 Nov = normal. Coach/eval data still empty. Changed approach: checked actual run times vs the fix instead of trusting the code.
- 2026-11-27 (Fri, half day): systems green (holiday). ACTIONABLE: found + fixed half-day close bug before the open (Claude bot would have held positions over the weekend; swing would have skipped the close) - 10 tests, CI green. No size change. Changed approach: checked the calendar against the bot's fixed times instead of results (no new trades to score).
- 2026-11-26 (Thu, holiday): systems all green; swing twin fix confirmed in real logs (second run refused by broker, backup exited). ACTIONABLE (small): X multiplier has no live skill (higher X days worse, n26) -> no change, rule set for day 20; TREND-A data path closed. Holiday news plan. Changed approach: judged the sizing layer instead of entries/exits.
- 2026-11-25 (Wed): systems: all green, but FOUND + FIXED swing double trading (backup run re-shorted after the first run covered) -> one trading run per day + 4 tests. ACTIONABLE: inverse leg kept (helps recent 60d/6m/12m and both long halves). No tag at 20 -> no size change. Coach empty again. Changed approach: audited swing execution logs instead of the Claude bot.
- 2026-11-24 (Tue): systems OK (all 23 Nov runs green). ACTIONABLE: PAPER gate answered: no eval_signal setup passes 10 yrs (ORB30 -0.045R, TREND11 +0.03R) -> keep PAPER; against-gap ORB30 negative on NQ 10y (t-3.4), ES and 60d -> new paper account SIGG + coach row. Fixed scorecard crash on NQ shadow rows. Changed approach: tested the chat's own gate instead of new ideas.
- 2026-11-23 (Mon): systems OK (no runs since Fri, all green). ACTIONABLE: ORB exit grid on his real rule -> keep 3R OCO bracket untouched (BE move -0.27R/trade recent with 17:30 exit, -0.09R 10-yr high vol; early close at 17:30 -0.10R) -> coach row + news plan. No bot change (no tag at 20). Changed approach: exits instead of entry filters (entry filters were dead 3 runs in a row).
- 2026-11-22 (Sun): systems OK (no runs since Fri 22:26 UTC except tests push, all green; 8/8 tests pass locally). No coach notes, no eval days logged (Day 1 still missing). ACTIONABLE (small): ORB after-crash / Thanksgiving-week split = no filter (non-monotonic) -> stop that path; Monday plan: normal size, avoid the 15:45 Berlin PMI spike inside the range. News brief + events refreshed (Nvidia CEO no-return, ~99% Dec hike odds, Wed 14:30 data cluster).
- 2026-11-21 (Sat): systems OK. ACTIONABLE: (1) BUG FIX - TREND-A skipped the 20 Nov +2R short because crosses were counted on IEX bars; now full-volume bars (test + real-data check). (2) ORB 2nd try after a stop = dead (+0.05R, doubles worst day) -> coach row. (3) Shadow bar passed formally but rejected as beta, new bar set. Changed approach vs 20 Nov: compared bot decisions vs scorer (found the bug).
- 2026-11-20 (Fri): systems OK (all 19 Nov runs green; no Claude positions). Eval BOUGHT 19 Nov (2 accounts) -> Day 1 today. ACTIONABLE: (1) 10-yr check of his ORB rule: VWAP filter is a no-op, gap filter not confirmed with the 40-pt cap, recent +0.65R = regime (high-vol analog ~0R) -> no filter; (2) size: 2-3 MNQ too small (3 MNQ pass 41%/6% vs 6 MNQ 92%/24%, recent/10-yr) -> told him 5-6 MNQ. No bot code change (no tag at 20). Changed approach vs 19 Nov (did a research cell).
- 2026-11-19 (Thu): systems: 1 swing run crashed (twin runs traded the same second) -> FIXED with fixed daily order ids + test + CI + dry run. ACTIONABLE: fix; HQ events list now from a calendar file. No size change (no tag at 20). Research light this run (scorecard+news). Next run must do a research cell (shadow 09:52 skips or weak_S time split).
- 2026-11-18 (Wed): systems OK (all 17 Nov runs green incl. 4 bot-test runs; no Claude positions overnight; winner management ran once, no errors). ACTIONABLE: (1) new live scorecard + shadow scoring tools (no tag at 20 trades yet -> no size change); (2) 17 Nov winner rule confirmed on 60 days of recent data (+0.02R, best days +20%, same losses); (3) IPO guard added (no trades on IPO days 1-2; day-1 median -3%, n51) before Anthropic lists 19 Nov.
- 2026-11-17 (Tue): systems OK (all 16 Nov runs green, no Claude positions). ACTIONABLE: after a bold loss (-$1,354) keep the bold play (~8-9% pass; 1 MNQ grinding ~0.5%); if breached, reset $39 within 14 days (same static floor) instead of a new account (fresh ~36%). No code change (paper variants already restart).
- 2026-11-16 (Mon): systems OK (Fri runs + weekend dispatches green; no Claude positions). ACTIONABLE: bold play works the same BEFORE class (entry 15:45 Berlin: 35-39% pass in 10d vs 18-22% fixed, 18/18 cells, fresh 2026 data 28-38%) -> added paper variant v4p. No purchase mail found; static offer ends today -> told him.
- 2026-11-15 (Sun): systems OK (all 13 Nov runs green; 14 Nov only his manual swing dispatch, OK; no Claude positions; swing holds SPY 19 + BIL 392). Shadow 13 Nov v3s -$740 (TREND-A short stop) -> v3s -$1,779 day 5, dead. ACTIONABLE: changed approach (2 runs said the edge is ~0): BOLD play (one trade/day, target = rest of +$3,000) passes 37% in 10 days vs 22% for the $750/2R plan, 18/18 neighbours, both halves, fresh 2026 data, EOD trailing too. Added paper variant v4b. Recommendation to him (eval rule = his call).
- 2026-11-14 (Sat): systems OK (all 13 Nov runs green; no Claude positions; Claude -$760 on rule TREND-A short in TQQQ). ACTIONABLE: (1) TREND-A out-of-sample Aug 2025-Nov 2026 via QQQ 1h: ~0 (2026 -0.10R n108) -> quote coin-flip odds (~21%/10d, ~30%/30d), EV ~ -$10 per $39 eval; decision on buying by Mon 16 Nov is his. (2) Found why 09:52/11:52 market-watch runs are missing: trigger cron has only 14:52 -> asked him. event_risk tally 5/6 (13 Nov 0.40 down: scored Monday).
- 2026-11-13 (Fri): systems OK (all 12 Nov runs green; swing caught up: bought 13 QQQ -> 14 QQQ / 19 SPY / 266 BIL; Claude bot +$562 on QQQM TREND-A 2R target, no overnight positions; Claude total +$142). ACTIONABLE (small): calendar test -> NO opex-week skip (fails 15-20 half), Black Friday 27 Nov half day 13:00 NY close -> be flat by 18:55 Berlin. Eval still not bought per memory -> remind: static-floor offer ends Mon 16 Nov. event_risk running 3/5 (12 Nov 0.3 too cautious: QQQ +1.1%, NQ range 608 normal).
- 2026-11-12 (Thu): systems: swing bot did NOT trade 11 Nov (GitHub runner never picked up the 14:49 NY job, it sat queued ~2h; the later run started 16:21 NY = closed). QQQ closed 690.4 > MA200 681.7 -> core should have re-entered; next run (12 Nov) catches up by itself. Market watch 09:52/11:52 runs did not reach GitHub on 11 Nov (0 Claude trades); tried to make its git step robust (fetch + checkout -B main origin/main) but editing scheduled tasks is blocked -> told Felix. Shadow 11 Nov: v3s no trade (TREND11 >4 crosses), v2live TREND11 -$266, v1 ORB +$917. ACTIONABLE: rule-type study -> static floor 40.7% vs EOD trailing 31.8% vs eval-consistency 50% 17.8% (21 days) -> buy Top One static offer by Mon 16 Nov; avoid eval consistency rules.
- 2026-11-11 (Wed, real Day 2): systems OK (all 10 Nov runs green; swing sold 95 QQQ (below MA200) + bought 19 SPY, 1 QQQ left inside band; no Claude positions overnight). v3s/v2 10 Nov: TREND-A long stopped -$662; v1 ORB -$444. ACTIONABLE: (1) claude_bot fix - one Claude trade per symbol per day (DELL idea retried after a sleeve-cap rejection and filled twice: 34 sh instead of ~13-21). (2) From -$662, $750 + full 30-day window = 26% pass (random ~19%); $1000/$1250 worse (24/23%). After another loss -> 1 MNQ. (3) Gap-direction filter dead (fails ES).
- 2026-11-10 (Tue, Day 1): ACTIONABLE. (1) BUG: swing_v3 did NOT trade 9 Nov (MA200 sell of ~21 QQQ missed): a leftover GTC stop from 6 Nov counted as a 'waiting order' -> every run exited. Fixed (stops ignored in that check, then cancelled) + 50/50 QQQ+SPY done. (2) BUG: eval_forward push failed 9 Nov (v3/v3s files not git-added -> 'unstaged changes'); fixed + push failure now fails the job; re-run pushed. (3) Static floor: using the full 30-day window (~20 trading days) instead of stopping at day 10 = pass 29.6% -> 40.6% (static.py). nq_log 9 Nov scheduled run failed with 0 jobs (GitHub startup glitch), manual re-run OK. diag confirmed the blocker: OPEN GTC SELL STOP 96 QQQ @636.32 from 6 Nov; next live run cancels it. 3 swing dry runs OK (tonight's target: QQQ -0.38x short leg, SPY +0.31x, rest BIL). Local container clone diverges each run -> work on a branch from origin/main.
- 2026-11-09 (Mon): systems OK (all green Fri; weekend only 2 manual swing dry runs; swing will SELL ~21 QQQ Mon close: new MA200 filter, QQQ 657 < 680). Actionable: CPI/PPI days are NOT worse for v2 (CPI dates 2024-25 TREND-A +0.45R n=9) -> trade normally; added v2live shadow of the real eval. ATR10 616 -> stop 154 -> 2 MNQ.
- 2026-11-08 (chat): ACTIONABLE: swing_v3 got a 200d trend filter and lost the 3% stop (both multi-year tested). No new NQ eval edge (PM13:30 failed fresh), size ladders dead.
- 2026-11-07 (Sat): systems OK (all workflows green 6 Nov, no Claude positions overnight; swing holds 96 QQQ). Actionable: vol-spike regime (vr 1.54 now) does NOT lower v2 pass odds (39-40% vs 34% overall, random 19%); vol filter/half size both make it worse -> keep v2 at $750, GO for Monday unless news changes. TREND11 weaker than thought (+0.01R, 6/11). CPI Tue 10 Nov 14:30 Berlin.
- 2026-11-08 (Sun): systems OK (no runs on weekend, all green Fri). Actionable: realistic v2 pass odds are ~25% (random ~20%), not 37% - TREND11 mostly stacks onto an open TREND-A. No variant beats plain v2 $750. GO Monday with v2, 2 MNQ (154-pt stop). ES data found (2020-24): TREND-A weakly confirmed.

9 Nov 2026 (chat session, 08:00 Berlin) - scen25.py + classtime.py/ct2.py (~45 cells):
- 25 scenarios (5 gap buckets x 5 open->close buckets, NQ 2015-25): v2 wins on strong trend days (+0.65..+1.95R), loses on chop (-0.5..-1.25R);
  flat open + chop = 17% of days, -0.70R. Post-crash analogs n=82 -0.07R/day (tiny cells).
- PRE-CLASS entry (his classes start 16:00 Berlin Mon-Thu): A at 10:00 NY th0.3% 3R + TREND11 = pass 25.7% / breach 0.3% vs v2 25.3% / 0.7%;
  09:55 th0.3 3R +B 26.3%; neighbours 25.4-26.3%. Random 17.5-21%. Single-trade-only variants 7-22% (too few trades). => timing-NEUTRAL option, not an edge.
  Fresh NQ 5m Sep 15-Nov 6: TREND-A -0.14R n17, PRE10:00 -0.05R n13, TREND11 +0.13R n28 (tiny). Not adopted as a change; offered as a practical alternative.
- Firm check 9 Nov (search only, site fetch not possible in session): Elite Access $39 any size, activation 25K $139 / 50K $189, 30 days, no DLL in eval,
  max 3 minis/30 micros (50K), funded DLL $1,000 soft, 40% consistency, 5 profitable days >= $250, buffer, close by 16:10 ET (auto ~16:00), NO bots/EAs (manual only).

9 Nov 2026 (chat, 08:15-08:30 Berlin) - chop.py/chop2.py/fade.py/tradeoff.py + ES check (~70 cells):
- Entry-time chop detectors (NQ 2015-25): efficiency ratio ER = |close-open| / sum|5m moves| since 9:30 is monotonic for both setups.
  TREND-A: ER q1 -0.08R, q4 +0.34R (both halves). TREND11: <=1 VWAP cross +0.13R, >=4 crosses -0.06R. Trades in gap direction better (A +0.24 vs +0.03).
- Filters raise R/trade but usually LOWER pass rate (fewer trades). Exception: A ER>=0.36 (pass 25.3->26.5%).
- ADOPTED as paper variant v3 (PLAN=v3, logs/plan_forward_v3.md, from 9 Nov): TREND-A only if ER>=0.36; TREND11 only if <=4 VWAP crosses (9:30 RTH VWAP).
  10-yr: pass 27.5% / breach 0.3% vs v2 25.3% / 0.7%; 15-20 26.7 vs 23.6; 21-25 28.4 vs 27.4; neighbours (ER .30-.42, vx 3-5) 24.9-27.8%.
  Flat-open chop days: -$357/day vs v2 -$457. ES 2020-24 (independent): TREND-A ER>=.36 +0.23R vs <.36 -0.10R; TREND11 vx>4 -0.36R (n60) vs <=4 +0.04R.
  NOT re-measured vs random direction with filters. Thresholds chosen in-sample -> expect less live.
- DEAD: VWAP fade on low-ER mornings (10:30/11:00/11:30, 36 cells): negative or inconsistent.
- FRESH WARNING: forward sim 15 Sep-6 Nov 2026 (yfinance 5m): v2 and v3 both 0/3 passes (timeouts -$793, -$1,750/-$1,793, +$275), 4th attempt -$1.1k/-$1.2k.
  0/3 at a true 25% pass rate has ~42% probability -> not proof the plan is broken, but no live evidence it works.
- tools/eval_helper_v3.pine: TradingView indicator (9:30 VWAP, ER, VWAP crosses, stop, MNQ, v3 labels at 10:30/11:00 NY). Untested in TradingView.
- Open path added: blind replay of the Claude bot on post-knowledge-cutoff days (Jul-Oct 2026) with point-in-time info only.

9 Nov 2026 (chat, 09:10-09:30 Berlin) - "test all paths":
- BUG FIXED (tools/eval_forward.py): the CLAUDE virtual NQ eval never traded. Ideas had risk_usd $150-200 (base x X 0.25) vs ~140-pt stops = $280+/MNQ
  -> int(R/dist) = 0 -> logged misleadingly as "too close to the max-loss floor". Now rounds up to 1 MNQ if 1 contract <= $600 and fits the room,
  else logs the real reason. Rebuilt state: 6 Nov ideas would have been -$353 and -$279 (1 MNQ each). ORB/TREND accounts unchanged.
- PATH 3 (second setup on non-TREND-A days, path3.py, 44 cells): late trend 11:00-12:30 with move+VWAP side is ~0 without filter;
  with ER>=0.4: +0.17..+0.23R but only 66-96 trades in 10.5 yrs (~0.35 per 10-day eval) and ER>=0.3 neighbours ~0 -> NOT adopted (noise risk, too rare).
- PATH 5 (swing QQQ vs 50/50 QQQ+SPY, path5.py, MA200 version, costs incl.): cap2 QQQ 22.7%/Sharpe 0.91/maxDD -42% vs 50/50 20.3%/0.97/-32%;
  both sub-periods better Sharpe (0.67 vs 0.61; 1.31 vs 1.29). No-margin cap1: QQQ 17.8%/0.86/-35% vs 50/50 16.3%/0.95/-26%.
  DECISION: adopt 50/50 QQQ+SPY in the PAPER swing bot, implemented by the night worker AFTER today's close (do not touch swing_v3.py before the
  9 Nov 15:54 NY run: it must sell ~21 QQQ). Spec: two sleeves, identical rules per ETF, 50% capital each, SPY own MA200/IBS/vol; dry-run 3x.
- PATH 4: Claude stock bot 8 trades (weak_S 4, gapfade 2+, others) = far below 60; nothing to judge.
- PATH 1 (blind replay): web search cannot give point-in-time news (articles written after the close leak). Cleaner source: GDELT (timestamped
  headlines, free) for Jul-Oct 2026 + yfinance prices. Not started.

## Open paths (ranked, 12 Nov)
0. Eval purchase: Top One static-floor offer ends 16 Nov; if he picks another firm, re-run rules_cmp.py with its exact rules (DD type, consistency, DLL, window).
1. Implement swing 50/50 QQQ+SPY (paper) after 9 Nov close; real-money candidate = 50/50 cap 1.0 after 2-3 months paper matching backtest.
2. Track eval v2 vs v3 nightly (logs/plan_forward_v2live.md vs _v3.md) and his real fills.
3. CLAUDE NQ virtual eval now trades: score after 20 ideas (by setup tag) vs ORB/TREND rule accounts.
4. Blind replay of Claude decisions on Jul-Oct 2026 using GDELT timestamped headlines (no look-ahead).
5. Forward-log late trend (ER>=0.4, non-TREND-A days) at zero cost; judge after 30 signals.
6. Claude stock bot per-setup score after 60 trades.
7. Re-test PM13:30 in May 2027.

9 Nov 2026 evening (chat) - scenario/analog work:
- STATIC DRAWDOWN: Top One checkout says Elite Access bought 2-16 Nov has a STATIC eval drawdown (floor fixed at $48,000). Pass sim (q3 with
  static floor): v2 32.0% / breach 0.6%, v3s 31.8% / 0.4% (trailing was 25.3 / 26.5). Random-direction static ~21-26%. Activation 25% off with ACTIVATE25 to 1 Dec ($142).
- ANALOG MODEL (analog.py, kNN K=100 on 8 features at 10:00/10:30/11:00/12:00 NY; fit 2015-20, test 2021-25): rest-of-day DIRECTION hit 50-54%,
  corr -0.06..+0.07 -> no skill. 'Strong' subsets 60-62% at n 114-185 (likely noise, 4 checkpoints). Momentum sign at 10:30 = 56% (n 1133).
  RANGE forecast corr ~0.3 -> useful for expected remaining move. Tool: tools/live_analog.py (prints analog stats for today's latest checkpoint).
- 8:30 RELEASE MORNINGS (news830.py, top 15% 8:30-8:45 ranges, n 386): v3s TREND-A +0.17R (same as normal days), TREND11 +0.05R, day range 1.16x.
  -> CPI/PPI days: trade normally (confirms earlier).
- PLAYBOOK (playbook.py, v3s by opening gap): flat open +-0.3% (41% of days) ~ +$12/day (no edge); gap days +$170..+$220/day.
  TREND-A triggers on 30% of days, wins 45%, +0.17R. TREND11 WITHOUT a TREND-A day: +0.00R (n 1039) -> its value is only variance for the pass.
  No trade at all on 29% of days.

16 Nov 2026 (chat with Felix, midday) - REGIME LAYER added (agent event check -> ideas/regime.json -> claude_bot.py obeys; scorecard logs/regime_score.md)
- New: tools/regime.py (agent writes mode/size/plan/flatten), claude_bot.py reads it (can only shrink size, veto TREND-A, flatten),
  tools/regime_score.py (evening: fixed rule alone vs with agent, counted from 16 Nov), tests/test_regime_paths.py (10 cases, fake Alpaca, CI workflow tests.yml).
  Scheduled task "Regime check" runs 09:07, 10:07, 13:07 NY.
- STRICTNESS test (research/regime/strictness.py, 12 triggers x 3 size cuts = 36 cells; NQ 2015-Jul 2025, 796 TREND-A trades, +0.158R, +125.5R, DD -13.2R):
  cut on 8:30 data days: -29.9R (x0.5) .. -59.9R (off); data days avg +0.268R, negative in 1/11 yrs  => never cut for pre-open data.
  gap>=1.0%: -9.2..-18.5R | gap>=1.5%: -3.9..-7.8R | gap>=2.0%: -3.8..-7.6R (2015-20 -0.36R, 2021-25 +0.72R: unstable, not a rule).
  first 35 min range >=0.6x ATR: -16..-32R | >=0.8x: -9..-19R. prev |ret|>=2%: +1.1..+2.3R (noise). prev range>=2xATR: -3.9..-7.8R.
  FOMC decision days: n=16, -0.314R (15-20 -0.63, 21-25 -0.12), off = +5.0R  => TREND-A off on FOMC decision days (small n, consistent with earlier -0.77R n=11).
  => DEFAULTS: event = size 0.75 / plan on; stress = 0.25 / off, reserved for shocks without precedent. Mechanical caution does not pay; the agent
     must earn its keep on things history cannot test (judged by the scorecard after 20+ days). DEAD: gap/volatility/data-day size cuts.

16 Nov 2026 (midday check, 13:15 NY) - first live day of the REGIME layer
- Ran: Regime check 09:07 / 10:07 / 13:07 NY all pushed (4 calls today, all NORMAL x1.00, TREND-A on). Market watch 09:52 + 11:52 pushed ideas (restored cron works).
  GitHub: 9 "Claude paper bot" runs since 09:13 NY, all green; Regime line in every run. Scheduled runs are sparse (gaps 30-90 min); the 10:07 regime push
  started the run that waited for 10:30 -> TREND-A check happened at 10:30 sharp. Keep the 10:07 check for that reason alone.
- Traded: TREND-A SHORT 824 TQQQ @53.69 (QQQ -1.03% first hour, below VWAP, 2 crosses) -> stopped, -$750. Ideas: RBLX, ARM, HOOD shorts ([weak_S], $80-105 risk
  after X 0.27-0.35), open, about +$67. Day -$727 at 13:08, total -$1,346. losers_today 1.
- Agent verdict today: NORMAL was the right call BY ITS RULES (gap/weak open only, no open event); effect vs fixed rule = $0. No rule change from one day.
- Defects fixed: (1) regime reason was cut at 200 chars (now 300); (2) agent wrote "X already cuts size" - wrong for TREND-A, which is fixed $750 and ignores X.
  Prompt now says so: the agent's size_mult is the ONLY thing that shrinks TREND-A.
- Observation, not acted on (needs his decision): the sleeve's P&L is dominated by fixed-size TREND-A (-760, +562, -750 = -$948 of -$1,346) while Claude's own ideas
  are sized $80-105 on high-vol days. TREND-A out-of-sample since Aug 2025 is ~0R. Option: run TREND-A at $375 on paper until the 20-day scorecard is in.

19 Nov 2026 (chat, 02:00 Berlin) - PER-SETUP SIZING (research/improve1119/)
- Data: 60d 5-min (96 stocks, decisions 09:52/11:52/14:52 with 15-min delay, cost 0.05%/side) + 2y hourly (cost 0.03%/side).
- weak_S/rs (relative-weakness short, the most-traded setup): 60d all +0.024R (n 986; 1st half -0.075, 2nd +0.078); 14:52 entries -0.070R
  and negative in all 3 thirds; 2y hourly -0.062/-0.044/-0.052R early/mid/late, negative in both halves. Live: 15 trades -0.63R, -$512.
- Long relative strength (strong_L), fade of strength, buying weakness: all negative (-0.03..-0.22R). Market-trend filter (QQQ vs 20/50d):
  60d says helps, 2y says the opposite -> regime noise, NOT adopted. Exit variants (fixed 2R/3R, current BE+trail+4R, BE at 1.5R,
  trail only, hold): within +-0.02R of each other in every third -> current exit kept.
- ADOPTED in claude_bot.py: tag_policy(): [weak_S]/[rs] x0.5 size and no new entries after 13:00 NY; [news]/[newsreact]/[felix]
  unchanged (live 5 filled, +4.6R). Test tests/test_tag_policy.py (9 cases) in CI. Live counterfactual on the 27 logged trades:
  -$624 -> -$365 (+$259). Judge again after 20 more rs-family trades.
