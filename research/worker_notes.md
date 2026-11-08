# Night worker notes (read first every run)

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

## 2. Open paths (ranked)
1. NEW idea family for the eval: is there a second setup with its own edge at a time NOT overlapping TREND-A (e.g. 13:30-14:30 NY) to add trades without stacking risk? Check NQ + ES (ES file now known).
2. Intraday breach risk: model open-trade drawdown vs floor with 4 MNQ on (forward tester does this; sim does not).
3. Size ladder for the eval: $750 first trades, larger after a winner / when room grows (pass rate vs breach), under current wide stops.
4. News-day rules for 9-20 Nov: CPI Tue 10 Nov 14:30 Berlin (CPI days TREND +0.34R n=15 — keep trading), NVDA earnings ~18 Nov after close (check next-day TREND results on NVDA/mega-cap earnings days).
5. Fresh-data check (Aug-Nov 2026 via yfinance 5m 60d) of TREND-A vs TREND11 on current regime; plan_forward v1/v2 already logs this live.
6. Paper bots: Claude-bot setup tags too few trades to judge (weak_S, gapfade_S); swing_v3 event_risk needs 10+ days of calls.

## 3. Forward / scoring
Plan forward (no trading 7-8 Nov weekend; attempt #1 from 5 Nov): after 6 Nov  v1 -$1,128 (ORB skipped 5 Nov: 426-pt stop; TREND11 -517, -611) | v2 -$109 (TREND-A +1,019; TREND11 -517, -611).
Claude bot: total -$428 (6 Nov -$85: ABNB gapfade_S -$78, ISRG weak_S ~-$7). Swing total -$2,316.
event_risk calls: 6 Nov 0.2 'down' -> no policy hit -> OK. Running 1/1. X calls: 0.25 all day 6 Nov (no score yet; need rule for scoring X).

## 4. Usefulness log
- 2026-11-07 (Sat): systems OK (all workflows green 6 Nov, no Claude positions overnight; swing holds 96 QQQ). Actionable: vol-spike regime (vr 1.54 now) does NOT lower v2 pass odds (39-40% vs 34% overall, random 19%); vol filter/half size both make it worse -> keep v2 at $750, GO for Monday unless news changes. TREND11 weaker than thought (+0.01R, 6/11). CPI Tue 10 Nov 14:30 Berlin.
- 2026-11-08 (Sun): systems OK (no runs on weekend, all green Fri). Actionable: realistic v2 pass odds are ~25% (random ~20%), not 37% - TREND11 mostly stacks onto an open TREND-A. No variant beats plain v2 $750. GO Monday with v2, 2 MNQ (154-pt stop). ES data found (2020-24): TREND-A weakly confirmed.
