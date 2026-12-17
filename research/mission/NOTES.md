# Trading Mission – working notes (public repo: no account numbers / personal data)

## CURRENT STATE (updated 13 Dec 2026 ~07:20 Berlin, worker run E) - read this first
- Paper engine (tools/bf_live.py + research/brute/live_tomorrow.json): mrd (QQQ/SMH/XLK), pead + peadw (346 names), rot (TLT/IAU),
  tme (VGLT month-end, first 28 Dec), auct (SPTL short before 30y auctions, first 6 Jan). Gross cap 1.9x. MOC option built, OFF.
- BLOCKER: all GitHub workflows except tests are disabled_manually -> engine does not run until Felix enables 'BF live engine (paper)'.
- Engine code verified = research rules (m4_replay*.md, 100% on 2023-26); CI locks engine, core shadow, PEAD shadow together
  (tests/test_replay.py, tests/test_pead_replay.py). Run all tests: bash tools/run_tests.sh (~2 min).
- Real money: 1k EUR -> IBKR option D (tools/optd_ticket.py; shadow = research exactly). CFD engine (MRD-QQQ + tme/auct on TLT CFDs)
  only from ~3.5-4k USD (m7_cfd_*.md, shadow tools/cfd_shadow.py). Yield futures from ~2.6-3.3k USD.
- Research is saturated at daily ETF/large-cap level: ~150 families tested (see 'Closed' lists). Prefer engine/shadow checks,
  forward-data reviews, and only genuinely new data sources.
- Market now (13 Dec): QQQ 21d vol ~41-48% -> core swings ~2x, M4 3-month band breaks ~32% of the time from such starts (m4_band_highvol.md):
  a winter band break = review, not proof. Option D now = ~16% Nasdaq + money market (vol cut), median 3-month +1.6% from such starts.
- Run E (13 Dec 05:17-07:30 Berlin): PEAD data path hardened (yfinance silent-None retry; 15:50 re-fetch of today's release without EPS surprise);
  PEAD 15:50 decision = EOD rule on 292 real recent events (99.7%); new data sources tested and closed: analyst ratings, share buybacks.
- Run F (13 Dec 07:17-07:40 Berlin) deeper checks on NEVER-USED history (FRED yields, gold since 1975, Ken French, fiscaldata auctions 1979+):
  proof ranking of live sleeves: tme strongest (absent before 1986, strong since = index-rebalancing flow, t -2..-4.7) > MRD (real, weak) >
  PEAD (weak since 2013) > ROT (1975-2004 Sharpe 0.31, mostly a 2005-26 gold/falling-yield story) > auct (no effect 1979-2001, recent only).
  Option D holds 1975-2004 (Sharpe ~market, DD 1/3). Stock-level seasonality, low-vol, earnings peer spillover: FAIL.
  Run F tool changes (no engine change): scorecard line mrd_autocorr (MRD alarm if QQQ 252d lag-1 autocorr > +0.10; MRD lost money
  on NDX 1986-94 when it was +0.1..+0.3), cfd_shadow shows MRD+tme-only total, watch_shadow + fomc_safe (GLD+TLT into FOMC, 2027 dates).
  New reachable data: fiscaldata API (auctions 1979+), Fed historical FOMC pages, github datasets/gold-prices, Ken French, Cboe P/C (frozen 2019).
- Run G (13 Dec 08:17-11:35 Berlin): ENGINE fixes (from an independent review, no logic bugs found): startup retry on transient Alpaca
  errors (run_with_retry), phantom ledger records dropped at startup (prune_phantoms), per-sleeve config flag "off": true (no new entries,
  exits unchanged). 50 tests (bash tools/run_tests.sh). KEY RESEARCH: PEAD point-in-time (S&P 500 membership from Wikipedia old revisions;
  later-removed names added): ~0..+1%/trade since 2020, peadw ~0 -> expectation cut; engine honest base = WITHOUT PEAD (m4_engine_pit.md:
  Sharpe 1.34/1.34/1.60). Decision rules printed nightly by the scorecard ('PEAD decision rules' line). IBKR: fraction-eligible Xetra twins
  XNAS/IS04/4GLD/XEON -> optd_ticket.py --fractional (on target at 1k EUR). FAILs: intraday momentum, macro timing of GLD/TLT, FINRA short
  interest, NY Fed dealer positions, S&P 500 adds/deletes, Nasdaq-100 recon, MRD x VIX9D (watch).
  New reachable data: api.finra.org (short interest 2017+), markets.newyorkfed.org/api/pd, Wikipedia OLD revisions (w/index.php?oldid=...)
  still hold the S&P 500 (oldid 1329075976) and Nasdaq-100 (oldid 1330182941) change tables, cdn.cboe.com index histories (VIX9D...),
  www.ibkr.com/download/fracshare_stk.csv.
- Run H (17 Dec 05:21- Berlin): engine STILL OFF (missed 14-16 Dec; core shadow +2.5% in those days). Fading checks: tme weak on long bonds
  2022-26 (t 0.85, 2026 negative) but intact on mid/short bonds and no front-running shift -> keep, review rule Dec-May; auct steady ~+30 bp;
  ROT = gold trend bet now (corr to MRD positive). New Cboe data (VVIX, COR1M/3M, DSPX, VXN, VRP) and 30y auction quality: all FAIL
  (COR1M watch, forward record in scorecard). Option D: VXN sizing / quarterly / wider bands FAIL -> live rule stays.
  Tool: research/mission/pead_preopen_check.py (run during NY hours on reporter days).
- Run M (17 Dec 10:22- Berlin): option D ticket = order day (first Xetra day after month-end; Dec -> Mon 4 Jan), top-up of new cash,
  stale-price guard (review-fixed). MRD understood: a big-growth, negative-autocorrelation regime bet (lost 1947-98, Asia-Pac; works since
  1999, Japan since 2008; industries/small/value fail); autocorr size rule = real-money insurance only. New data: ECB API (yields, CISS),
  ECB dates, Ken French intl/industry/size: all FAILs except confirmations (euro month-end yields support tme).
- Time stamps: use `TZ=Europe/Berlin date` (earlier runs guessed stamps that ran hours ahead).

## M1 – verify MRD (12 Dec 2026, chat) – DONE
Files: m1_mrd_verify.py, m1_live_rule.md, m1_results_cost3bp.md, m1_results_cost10bp.md, m1_notrend.md
- Live rule = IBS<0.3 OR (RSI2<20 AND close>SMA200), 1/3 capital per symbol QQQ/SMH/XLK, held while signal on.
- Reproduced the brute-force number in-sample: 2016-2026 CAGR 23.5%, Sharpe 1.37, DD -19.3% (cost 0.03%/side).
- TRUE out-of-sample 2005-2015 (never used before): CAGR 7.3%, Sharpe 0.62, t 2.06, DD -15.8%. QQQ B&H same period: 10.8%, Sharpe 0.59, DD -53%.
- 2008: +11.9% while QQQ about -42% -> big value as crash protection.
- Cost-sensitive: at 0.06%/side unseen Sharpe 0.38; at 0.10%/side ~0. -> OK on Alpaca (no commission, liquid ETFs), NOT OK for a ~1,000 EUR IBKR account with minimum fees.
- Unseen symbols SPY+IWM: Sharpe 0.67 (2005-15), 0.66 (2016-26) -> effect generalizes, but weaker outside tech.
- Exposure ~65%: much of the return is beta to QQQ with lower drawdown, not pure alpha.
- Verdict: REAL but ~3x weaker than the backtest headline. Keep on paper. Do not expect 23%/yr. Realistic: QQQ-like return with about half the drawdown.
- Side finding: the pure AND-version (IBS<0.3 AND RSI2<20 AND >SMA200) fails out of sample (Sharpe 0.31); without SMA200 it holds (0.71 / 0.98).

## M2 – sprawl audit (12 Dec 2026, worker) – file m2_sprawl.md
- Claude bot + Swing workflows already disabled_manually (7 Dec). Live paper system = BF engine only.
- Regime agent (10:07 NY) = USELESS: writes regime.json for the disabled bot; 13 eval event calls in a row = NONE. Tried to pause it -> blocked by the permission guard -> Needs Felix.
- Market watch 3x/day: mostly useless (ideas for a disabled bot), BUT its 14:52 NY push of ideas/risk_x.json is the cron fallback that starts bf_live. Do not pause before that fallback is replaced.
- After ~19 Dec (eval ends): radar, eval sync, eval_signal/nq_log/eval_forward workflows can go.

## M3 chunk 1 – low-turnover monthly strategies for IBKR (12 Dec 2026, worker)
Files: m3_lowturnover.py (+ _cost10bp.md), m3_alpha_band.py (+ m3_small_account.md). Train 2005-15 picks lookback, test 2016-26.
- A QQQ>SMA6m: test Sharpe 0.81, t 2.68, CAGR 13.9, DD -28.6. QQQ B&H test 0.85 / 18.1% / -35%. Alpha vs QQQ t 0.64.
- B dual momentum top-1 (QQQ/SPY/TLT/GLD, 3m): test Sharpe 0.64 -> FAIL.
- C top-2 abs momentum (3m): test 0.73 -> FAIL.
- D vol-managed QQQ (15% target, monthly): test 0.93, t 3.09, DD -22.8. Small-account cost (1.25 EUR/ticket on 1,000 EUR) with 20% rebalance band: test 0.90, t 2.98, CAGR 14.0, DD -21.7, 7 tickets/yr; alpha vs QQQ +1.6%/yr, t 0.96.
- VERDICT: nothing has significant alpha vs QQQ. A and D are "QQQ with ~2/3 beta and ~35% less drawdown", not an edge. D-band is the best fit for the 1,000 EUR IBKR account if Felix wants smoother QQQ exposure (low fees, ~7 orders/yr). Not a money maker beyond buy & hold.
- 50/50 with MRD: TEST numbers are inflated (MRD was fit on 2016-26). Fair period 2005-15: B+MRD Sharpe 0.87, D+MRD 0.71.
- Practical: EU retail at IBKR usually cannot buy US-listed ETFs (PRIIPs/KID) -> use UCITS twins (Nasdaq-100 UCITS acc, e.g. on Xetra) + a money-market/short-bond UCITS ETF. Verify on IBKR before any plan.
- Next M3 ideas: turn-of-month on SPY/QQQ (daily data, ~12 trades/yr), overnight vs intraday split, pre-holiday, PEAD.

## M3 chunk 2 – turn-of-month on SPY/QQQ/XLK/TLT (12 Dec 2026, worker) – m3_tom.py / m3_tom.md
- Window fixed in advance (returns of day -1..+3), long only, 19% exposure.
- FAIL everywhere: best = QQQ test Sharpe 0.47, t 1.55 at 0.03%/side; train 0.22. TOM days only +1-4 bp/day better than other days. TLT negative in train.
- Remove path "TOM on equity indexes and bonds". (GLD TOM in the engine is a separate result from the brute force.)

## Next
- M2 sprawl cut. M3 edge #2/#3 (trend-following crash hedge, TOM, vol-managed QQQ). For IBKR small account: low-turnover only (monthly rebalance), because fees kill high turnover.

## MRD alpha vs beta (12 Dec 2026, chat) - path 8 DONE
File: m3_mrd_alpha.md. Unseen 2005-15: beta 0.39, alpha +3.1%/yr, alpha t 1.06 (NOT significant). 2016-26 (fit period): alpha 13.2%/yr, t 3.5.
Verdict: out of sample MRD is mostly low-beta QQQ exposure with small, unproven alpha. Value = drawdown control, not a money machine.
(qqq_same_expo column looks too low, likely an exposure-averaging bug; do not rely on it until rechecked.)

## Batch 1 (12 Dec 2026, chat) - file m3_batch1.md
- (a) MRD on 10 unseen symbols: positive almost everywhere (Sharpe 0.2-1.0) but alpha vs QQQ only significant in single periods (XLF 05-15 t 2.8, XLV 05-15 t 2.4, SOXX 16-26 t 3.5), never in both. SPY steady: Sharpe 0.63 / 0.64. -> Dip effect is broad but small; mostly low-beta exposure. FAIL as alpha.
- (b) Overnight vs intraday: gross overnight 3-6 bp/day, but 0.06% daily round trip kills it (all CAGR negative). FAIL.
- (c) Pre-holiday day: QQQ +16/+11 bp vs 5/8 bp normal, t 1.6/1.1; SPY t 1.1/1.9. Consistent sign, ~9 days/yr, too small to matter. WEAK, not traded.
- (d) Weekly sector momentum top-3 of 9: below SPY in both periods (excess t -0.26 / -1.28). FAIL.

## PEAD (12 Dec 2026, chat) - files m3_pead.md, m3_gapheld.md
- Earnings dataset (65 large caps, 2020-26): gap>3% & held -> 20d excess vs SPY +2.42%, t 3.56, positive in both halves (t 1.97 / 2.97); with surprise>0: +2.72%, t 3.83.
  BUT baseline (all events) is +0.64% (survivorship: tickers picked in 2026), so true edge ~+1.8%/event.
- Price-only proxy 2005-2026 (gap>=3% on 2x volume, held, same 65 stocks): edge vs same-stock baseline +1.05 / +0.23 / +0.61% per period, month-clustered t 0.14 -> NOT robust without real earnings dates.
- Verdict: INCONCLUSIVE, most promising lead so far. Next: real earnings dates back to ~2010 (yfinance Ticker.get_earnings_dates(limit=60)) for a broader universe (S&P 100), then test gap>3 & held & surprise>0, 20d hold, vs same-stock baseline, with cost 0.1% round trip. If t >= 2 in 2010-19 AND 2020-26 -> add to Alpaca paper engine as a daily-close entry.
## IBKR plan draft: Google Doc "IBKR – Real-money plan (draft)" in Drive/investing (not in repo: personal amounts).
## M6 eval: ~5 US trading days left (14-18 Dec). TREND1030 = +0.10R/trade, ~30% pass over a FULL 30 days -> far lower with 5 days left. Signals keep coming via workflow at no extra cost. Do not buy a new eval until a strategy passes paper forward test.

## PEAD with REAL earnings dates (12 Dec 2026, chat) - LIVE ON PAPER
- Files: pead_real.py/.md, pead_portfolio.py/.md, pead_events.csv (9,691 events, 107 large caps, 2003-2026).
- Rule gap>=5% & held & surprise>0, hold 40d, excess vs SPY after 0.10% cost: 2004-12 +2.80% (t 2.91), 2013-19 +3.13% (t 3.28), 2020-26 +2.47% (t 2.41). Baseline all events +0.14..0.53%.
- Quarter-clustered t: 2.06 / 3.25 / 1.64. Portfolio (10%/trade, max 10): alpha +5.2%/yr (t 1.89) / +5.2% (t 2.56) / +1.0% (t 0.27) -> weaker lately.
- Implemented: tools/pead.py + bf_live.py kind "pead" (load_pead, s_pead, pead_exits; protected from safety flatten), config research/brute/live_tomorrow.json (w 10%, max 5, hold 40), yfinance in bf_live.yml.
- Checks: tests/test_pead.py (signal rules, size, 40d hold, flatten protection) PASS locally + CI; live earnings fetch 107 symbols 60 s, 0 errors (2 runs); live code vs backtest on 191 real events Jul-Nov 2026: 191/191 agree, 13 buys.
- First live run: Mon 14 Dec 2026 15:35 NY. Next: watch logs/bf_live/2026-12-14.log for "PEAD earnings: N of 107"; weekly forward scorecard vs QQQ.

## Privacy fix (12 Dec 2026, worker)
- state/bf_ledger.json stored the raw Alpaca paper account id (public repo). bf_live now stores only acct_hash() = "h"+sha256[:12], and migrates a raw value once (ledger kept). Test added in tests/test_new_account.py (5/5 PASS); all 17 other tests pass locally (test_kill_stale hangs here on network, unrelated to bf_live).
- Top One eval account ids replaced by eval-x757 / eval-x758 in code, logs and notes. Old values remain in git history (no history rewrite on main).

## M4 forward scorecard (12 Dec 2026, worker) - BUILT
- tools/bf_scorecard.py (read-only, no keys): virtual equity from state/bf_ledger.json vs QQQ/SPY from start-day close, max DD, Sharpe, closed trades by sleeve (FIFO across days, sleeve from client_order_id), open positions, research expectations.
- Runs nightly in ledger.yml (22:50 UTC, continue-on-error) -> logs/bf_scorecard.md. tests/test_bf_scorecard.py (3 PASS) added to CI.

## Path 3: trend / bond-gold rotation next to MRD (12 Dec 2026, worker) - PASS -> LIVE ON PAPER
Files: m3_trend_hedge.py/.md, m3_rot_robust.py/.md, m3_rot_engine.py/.md
- Hedge A (TLT/GLD/IEF only when QQQ < 10m SMA): too rarely on (18%), unseen Sharpe 0.09 -> useless.
- Hedge B = monthly "hold the better of TLT/GLD by 6m return if > 0, else cash": alone unseen 2005-15 Sharpe 0.67, 2016-26 0.43 (weak alone),
  but corr with MRD ~ -0.1 -> 50/50 MRD + B: 2005-15 Sharpe 0.98, t 3.25, alpha t 2.82; 2016-26 1.30.
- Robust: 20 variants (TLT/GLD/IEF sets, 3-12m): 50/50 combo unseen Sharpe 0.65-0.99, median 0.875; 16-26 median 1.31.
- Engine-faithful (TLT/IAU, 126 trading days, decided at month-end close, 50% on top of MRD+TOM): 2006-15 Sharpe 0.68 -> 0.96, t 3.04, CAGR 8.5 -> 14.4%, DD -15.7 -> -17.3; 2016-26 1.47 -> 1.52. Lookbacks 63-252: unseen 0.88-0.96. ~2.4 switches/yr.
- Bad years: 2013 (-12% rot), 2022 (-9%), 2026 YTD (-11%). Edge = diversification, not prediction.
- LIVE ON PAPER: bf_live kind "rot" (s_rot), config id rot w 0.5 lb 126, symbols TLT IAU. Decides on first run, month-end, or after a missed month-end (ledger rot_last). tests/test_rot.py 13 PASS, all bf tests pass.
- Mon 14 Dec expected: TLT -4.7%, IAU -11.8% (126d) -> cash. Engine momentum uses raw (unadjusted) Alpaca closes -> TLT ~2% low vs backtest (dividends); small.
- Also fits IBKR (2.4 orders/yr): candidate for the low-turnover real-money mix (next: vol-managed QQQ + rot).

## PEAD on 246 UNSEEN stocks (12 Dec 2026, worker) - files pead_wide.py/.md, pead_events_wide.csv
- Same live rule (gap>=5 held surprise>0, 40d, 0.10% cost), 20,226 events 2003-26, none of the 107 live symbols.
- Per trade vs SPY: 2004-12 +2.29% (t 3.77), 2013-19 +0.82% (t 1.50), 2020-26 +0.36% (t 0.51). Baseline all events: +1.05 / +0.58 / -0.47.
- Edge vs same-quarter baseline, quarter-clustered t: 2.19 / 0.33 / 0.80; all 2004-26 +0.89%, t 1.92.
- 20d hold: edge ~+0.2..0.8%/trade, positive in all 3 periods but small.
- VERDICT: PEAD is weaker out of universe (edge ~1/3 of the 107-stock number, weak since 2013). The 107-stock result was partly universe luck.
  Keep the paper sleeve as is (10%, max 5) as a forward test; do NOT widen the universe; expect ~+0.5..1%/trade, not +2.5%.

## M5/M7 prep: IBKR low-turnover mix (12 Dec 2026, worker) - m5_ibkr_mix.py/.md
- MIX = 50% vol-managed Nasdaq (15% vol target) + 50% TLT/GLD 6m rotation, monthly, 10-pt band, 1.40 EUR/order on 1,000 EUR + 0.05% spread.
- 2005-15: 10.0%/yr, Sharpe 0.99, DD -14.8%, alpha t 2.64; 2016-26: 9.3%/yr, Sharpe 0.85, DD -17.9%, alpha t 1.30. QQQ B&H 10.7 / 18.1%/yr, DD -53 / -35. ~8-13 tickets/yr.
- Fee drag ~1.3%/yr at 1,000 EUR. 70/30 variant: 9.4 / 10.6%/yr, Sharpe 0.86 / 0.91.
- Written into the Drive doc "IBKR - Real-money plan (draft)" as option D with UCITS tickers (LYMS, SXRC IE00BFM6TC58 TER 0.07%, 4GLD, XEON TER 0.10%) and an order ticket (2 LYMS + 5 XEON for the Nov-30 signal). Felix decides; nothing placed.
- Signal 30 Nov 2026: QQQ 21d vol 48% -> Nasdaq part 31%; TLT -2.7%, GLD -19% (6m) -> rotation in money market.

## Recheck: MRD exposure (12 Dec 2026, worker) - the "qqq_same_expo bug" was NOT a bug
- Real average gross exposure of MRD (mean of the 3 legs' on-flags) = 33.6% (2005-15) / 32.1% (2016-26); any leg on 46% / 42% of days.
- m1's "expo 65-69%" counted days with a non-zero return (incl. exit-cost days) -> overstated. qqq_same_expo in m3_mrd_alpha.md (QQQ x 0.33) is right.
- So unseen 2005-15: MRD 7.3%/yr at 1/3 average exposure vs QQQ at the same exposure 3.9%/yr (Sharpe 0.62 vs 0.58). MRD leaves ~2/3 of capital idle -> room for ROT/PEAD on the same paper account; typical gross stays well below 2x.

## Path 6: weekly short-term reversal (12 Dec 2026, worker) - FAIL - m3_reversal.py/.md
- Worst 10 (or 20) 5-day losers of 346 large/mid caps, 1-week hold, SPY hedge, 0.03%/side.
- 2005-15 Sharpe 0.80-0.93 (t 2.7-3.1) but driven by 2008 (+86%) and 2009 (+69%); 2016-26 Sharpe 0.24-0.25, alpha t ~0, DD -50..-56%.
- With SPY>SMA200 filter: 0.67 / 0.09. Zero-cost version still only 0.49 in 2016-26. Survivorship bias helps this test and it still fails -> dead edge.

## New path: 52-week-high and 12-1 momentum on large caps (12 Dec 2026, worker) - FAIL / too weak - m3_52wh.*, m3_mom_robust.*
- 52wH top10/30 monthly: below the equal-weight universe in both periods (excess t -2.35 / -0.97). FAIL.
- 12-1 momentum top10 on all 346: Sharpe 1.09 / 0.97, excess vs EW t 2.73 / 1.98, but DD -57 / -48% and the universe is today's names (survivorship).
- Robustness (24 variants x 2 universes): on the 107 live names (more later-losers) excess t only 0.8-1.4 in 2005-15; with an SPY>SMA200 filter 2016-26 excess t ~0. Swings -22% (2009), -14% (2021) vs EW.
- Verdict: not proven after the bias; huge drawdowns; do not add. Would need point-in-time index members to test fairly.

## PEAD split by volatility (12 Dec 2026, worker) - pead_split.py/.md
- Vol terciles (60d, cut 21% / 31%): 107 live names edge +1.8%/trade in mid AND high vol (t 2.58 / 4.50); 246 others +0.43 (mid) / +0.17 (high, 2013-26 ~0).
- Volatility does not explain the gap -> it is the universe (famous mega caps) or luck. No filter to add. Expectation for the paper sleeve stays ~+0.5..1%/trade.

## MRD rule on bonds / gold / non-US equity (12 Dec 2026, worker) - FAIL - m3_mrd_tltgld.*
- TLT/IEF/GLD/IAU: Sharpe -0.4..0.56, alpha vs own buy & hold <= 0 -> no dip effect in bonds/gold. Do not add to ROT symbols.
- EFA/EEM: strong 2005-15 (Sharpe 0.78/0.98, alpha t 2.6/3.3) but 2016-26 only 0.46/0.40, alpha t ~0.5 -> decayed like the broad dip effect. DIA weak (0.40/0.28).
- QQQ remains the best MRD market (2016-26 alpha t 3.0, 2005-15 1.1).

## M5 IBKR read-only bridge, step 1 (12 Dec 2026, worker) - tools/ibkr_flex.py
- Design: no API keys, no login by Claude. Felix creates ONE Activity Flex Query (Open Positions + Cash Report, XML) delivered daily by email.
  The worker reads the attachment from his mailbox (read-only), parses it in its sandbox, and writes the drift report + order ideas
  ONLY to Felix's private Drive doc (amounts/account = personal data, never into this public repo).
- tools/ibkr_flex.py: parse() -> NAV, cash, positions in base currency (drops accountId); drift() -> whole-share order ideas outside a 10-pt band, sells first.
- tests/test_ibkr_flex.py 8 PASS (synthetic statement), added to CI.
- Needs Felix: create the Flex Query + email delivery (steps in the IBKR plan doc).

## Vol-target overlay on the whole engine (12 Dec 2026, worker) - FAIL - m3_engine_voltarget.*
- Engine (MRD + 0.33 TOM + 0.5 ROT) no overlay: 2006-15 Sharpe 0.96, 2016-26 1.52. 12 overlay variants (10-15% target, 21/63d, cap 1/1.5): Sharpe 0.73-0.94 / 1.38-1.43 -> always worse.
- Only effect: lower DD in 2016-26 (-17.8 -> -11%) for much less return. MRD already sizes risk (in only on dips). Do not add.

## MRD execution: 15:50 entry vs close (12 Dec 2026, worker) - RISK FOUND - m1_exec_1550.py, m1_exec_15{45,50,55}.md
- Last ~60 days, 5-min data, QQQ/SMH/XLK: signal agreement 15:45 91%, 15:50 94%, 15:55 97% (vs end-of-day signal).
- On 15:50 signal days the close was on average 9-13 bp BELOW the 15:50 price (median -1..-3 bp; n ~55, t ~ -1.8, not significant yet).
- Sensitivity: +5 bp per MRD entry -> unseen 2005-15 Sharpe 0.65 -> 0.44; +10 bp -> 0.24 (2016-26: 1.36 -> 1.20 / 1.05). ~50 entries/yr/symbol.
- MOC (Alpaca tif=cls) is NOT a fix: paper fills cls as random partial fills (rest expires) and live CLS needs "contact sales"; cutoff 15:50.
- Action: bf_scorecard now reports every fill vs the official close per sleeve (bp). If MRD entries cost > ~5 bp after ~4 weeks, move MRD to a late pass (~15:58 market order). No engine timing change yet (weak evidence, more miss risk).
- Built (OFF by default): bf_live late_pass. Enable with cfg "late_pass": "15:58" and MRD p.at "15:58" -> MRD exits + entries once at 15:58 with fresh bars/latest trade (market DAY order, fills before 16:00). tests/test_late_pass.py 8 PASS; all 23 bf tests pass. Live config unchanged until the scorecard shows MRD entry slippage > ~5 bp.

## M4 yardstick: backtest of the live paper config (12 Dec 2026, worker) - m4_engine_expect.py/.md
- MRD + GLD TOM + PEAD(107) + ROT, 2006-15: 20.4%/yr, Sharpe 1.03, DD -20%, alpha t 2.62; 2016-26: 39.7%/yr, Sharpe 1.59, DD -24% (in-sample parts inflate this).
- Per sleeve 2006-15 (unseen for MRD/TOM/ROT rules): MRD 0.70, PEAD 0.68 (in-universe), ROT 0.67, GLD TOM -0.04 (t -0.13!).
- => GLD TOM REMOVED from the paper config (its 2016-26 Sharpe 0.91 was the brute-force fit period). No TOM position was open. Config now mrd+pead+rot.
- Forward yardsticks (2016-26, rolling): 1 week p10 -2.3% / median +0.8% / p90 +3.5%; 1 month -3.4 / +2.9 / +8.7%; 3 months -1.8 / +8.5 / +20.6%. Discount the median by ~half (in-sample bias).
- CORRECTION (m1_exec_exit.py/.md): counting only real trade days (first day of a signal = entry, first day off = exit; held days do not trade): entry cost +5.2 bp (median +0.5, t 0.88, n 34), exit cost 0.0 bp (n 34). The -9..-13 bp above included held days that never trade. -> Likely noise; ~0-5 bp. Keep watching in the scorecard; late pass stays off.
- ROT now uses dividend-adjusted Alpaca daily closes (Adjustment.ALL, SIP then IEX) for the 126-day momentum, like the backtest; falls back to raw closes on any error. Test added (test_rot.py 14 PASS); all 23 tests pass.

## bf_live start reliability (12 Dec 2026, worker)
- GitHub crons for bf_live fired 8-14 h late on 9-12 Dec (e.g. Fri 20:35 UTC cron ran Sat 10:42 UTC); the guard stopped them. 10 Dec all jobs failed (billing limit while the repo was private; repo now public).
- The only reliable daily start is still the market-watch 14:52 NY push (Claude task) -> keep it (M2).
- Added 7 cheap extra cron slots 14:07-15:37 NY (guard stops those before 14:40 in ~2 s). If even one fires on time, the engine starts without Claude.

## PEAD short side (12 Dec 2026, worker) - FAIL - pead_short.py/.md
- Gap <= -5%, not recovered, EPS miss -> short, 20/40d, after 0.10% + borrow. Both universes 2004-26: -0.37% / -0.51% per trade (t -0.9), edge vs baseline ~0. Sign flips by period. Short side has no edge (also: shorting on paper adds borrow/locate risk). Not added.

## ROT variants (12 Dec 2026, worker) - keep live version - m3_rot_variants.*
- Rule set in advance: change only if a variant beats live (TLT/IAU top-1) by >= 0.05 Sharpe in BOTH periods. None does.
- MRD + 0.5 ROT (no TOM): live 1.01 / 1.44. +SHY cash 1.01/1.45; +IEF 1.05/1.45; +DBC 0.95/1.66 (helps only 2016-26, i.e. 2021-22 commodities); top-2 0.96/1.47.
- Keep TLT/IAU top-1. Idle cash in SHY adds ~nothing (cash only ~18% of the time).

## PEAD hold 20 vs 40 days, 5 vs 10 slots (12 Dec 2026, worker) - no change - pead_hold.py/.md
- 107 names, alpha t vs SPY by period (04-12 / 13-19 / 20-26): 20d x5 slots 0.00 / 2.77 / 2.41; 40d x5 (LIVE) 1.79 / 3.06 / -0.04.
- 246 unseen names: all variants weak (alpha t -0.4..2.0, no variant good in all periods).
- Ranking flips by period -> noise, no robust winner. Keep live 40d x5. Picking 20d now would be fitting 2020-26.

## SPY/IWM dip sleeve next to MRD (12 Dec 2026, worker) - no change - m3_mrd_spyiwm.*
- Corr with live MRD 0.79 / 0.75 -> little diversification. 1/5 x 5 ETFs: 06-15 0.70 -> 0.76 but 16-26 1.36 -> 1.20; adding on top: 0.75 / 1.27. With ROT: 1.07/1.29 and 1.02/1.37 vs live 1.01/1.44.
- No variant better in both periods -> keep QQQ/SMH/XLK.

## Live-config smoke test (12 Dec 2026, worker) - tests/test_live_config_smoke.py
- Runs the REAL live_tomorrow.json (mrd + pead + rot) through fetch_daily and the 15:50 steps with a fake broker/data client: MRD buys 3 ETFs, PEAD buys a fake +8% gap beat, ROT picks IAU via adjusted closes, gross cap, late pass off, flatten keeps daily holds. 8 PASS. In CI.

## MRD by weekday (12 Dec 2026, worker) - no change - m3_mrd_weekday.*
- Held-day return (bp/day, 3 ETFs pooled; t overstated by correlation): Friday weakest in both periods (-1.0 bp t -0.17 / +14 bp t 1.65), Tue/Wed best (~+22..39 bp).
- Rule set in advance (skip a day only if t < -2 in both periods) -> no filter. Friday weakness = weekend effect hint, not tradeable alone.

## PEAD watch 14-22 Dec (12 Dec 2026, worker) - pead_week.py/.md
- Of the 107 paper names: ORCL (Mon 14 after close -> reacts Tue 15), GIS (Thu 17 pre-open), MU and NKE (Thu 17 after close -> Fri 18). So the PEAD sleeve can trade at most ~4 names this week; most likely 0-1 (needs gap >= +5% held + beat).
- Re-run weekly: python research/mission/pead_week.py 10

## Bootstrap of Sharpe (12 Dec 2026, worker) - m4_bootstrap.py/.md
- 21-day block bootstrap, 2000 paths. 2006-15 (unseen): MRD 0.31 / 0.71 / 1.11 (p5/median/p95), MRD+0.5ROT 0.53 / 0.99 / 1.45, QQQ 0.12 / 0.61 / 1.12.
- Chance MRD+0.5ROT has a higher Sharpe than QQQ on a random path: 85% (2006-15), 97% (2016-26). MRD alone: 65% / 95%.
- Sharpe < 0 in under 0.2% of paths. => The combo's risk-adjusted edge over QQQ is fairly robust; the absolute return edge is not (lower beta).

## MRD leverage next to ROT (12 Dec 2026, worker) - keep lev 1.0 - m4_leverage.*
- Gross cap 1.9x. MRD lev 1.0 + 0.5 ROT: 2006-15 14.7%/yr, Sharpe 1.01, DD -19% | 2016-26 27.5%, 1.44, -20% -> already ABOVE QQQ's return (11.7% / 18.1%) with ~half the drawdown (-53% / -35%).
- lev 1.5: 18.4% / 38.6%, Sharpe 0.96 / 1.44, DD -24 / -29%; lev 2.0: Sharpe 0.94 / 1.39, DD -25 / -35%. With 6% margin interest Sharpe drops further (0.89 / 0.86 unseen).
- Keep lev 1.0 on paper (best Sharpe, avg gross ~0.75x). Leverage is a later choice after the forward test, not now.

## M7: MRD after real IBKR costs by account size (12 Dec 2026, worker) - m7_cost_size.py/.md
- IBKR Tiered Xetra: max(1.35 EUR, 0.05%) + half-spread 0.02-0.04%. MRD cost/side: 1k EUR 0.43%, 3k 0.16%, 5k 0.10%, >=10k 0.07-0.09%.
- MRD + 0.5 ROT unseen 2006-15 Sharpe: 1k -1.7 | 3k ~0.1 | 5k 0.4-0.5 | >=10k 0.59-0.73 (QQQ 0.62). 2016-26: 1k -0.8 | 5k 0.9-1.0 | >=10k 1.1-1.2.
- VERDICT: the daily MRD edge does NOT survive IBKR EU costs at any realistic size for Felix (needs ~0.03%/side = zero-commission US ETFs). Real money: only low-turnover (option D / buy & hold). MRD stays a paper strategy unless Felix gets a zero-commission broker with US ETFs (check: EU rules usually block US ETFs).
- Zero-commission route check (web, 12 Dec): Alpaca says live accounts are open to non-US residents in "195+ countries" (Canada excluded), commission-free on US-listed securities, $1 minimum; Germany not named; no word on PRIIPs/KID. Alpaca also passported into 29 EEA countries (via WealthKernel -> "Alpaca Europe"), which may bring EU rules (no US ETFs). OPEN: Felix could ask Alpaca support whether a German resident can trade QQQ/SMH/XLK live. Only relevant AFTER the paper forward test passes.
  Sources: https://alpaca.markets/learn/live-trading-account-non-us , https://alpaca.markets/blog/alpaca-completes-eea-passporting-to-29-countries-expanding-access-to-regulated-investment-services-across-europe.md

## Option D shadow forward test (12 Dec 2026, worker) - tools/optd_shadow.py
- Rule frozen 12 Dec (same as m5_ibkr_mix.py, US proxies QQQ/TLT/GLD/SHY, 1.40 EUR/ticket on 1k + 0.05%). No orders anywhere.
- Shown nightly in logs/bf_scorecard.md from 14 Dec vs QQQ. Back-check 2 Nov-11 Dec 2026: D -2.25% vs QQQ -7.23%, DD -5.0%. Current weights QQQ 16% / SHY 84%.
- tests/test_optd_shadow.py 5 PASS, in CI.

## ALERT 12 Dec 2026 12:08 Berlin (worker): all workflows except tests.yml are disabled_manually
- Disabled at 11:23 (audit, eval_forward, market_alert, nq_log) and 11:54:59-11:55:07 (bf_live, eval_signal, ledger, hq_data, ...) by someone else (not this worker). Reason unknown.
- Not re-enabled (may be deliberate). Without bf_live the paper engine will not run Mon 14 Dec. Logged as Needs Felix + inbox (high).
- To enable (only if Felix wants): gh api -X PUT repos/felixelalfy-cloud/trading-bot/actions/workflows/bf_live.yml/enable (same for ledger.yml for the nightly scorecard).

## M7: option D in EUR terms (12 Dec 2026, worker) - m7_eur.py/.md
- All prices converted to EUR (unhedged UCITS twins), momentum in EUR, 1k account fees. EUR cash 0%: D 9.1%/yr Sharpe 0.73 DD -18% (2005-15); 8.3%, 0.73, -16% (2016-26).
- Nasdaq in EUR: 12.4%, 0.62, -47% / 17.6%, 0.82, -31%.
- => For Felix (EUR) option D is a drawdown tool (DD about half), Sharpe only ~equal to Nasdaq, return clearly lower. Not a money maker. Plain Nasdaq buy & hold = higher expected return, bigger falls.

## MRD with VIX filters (12 Dec 2026, worker) - FAIL (opposite) - m3_mrd_vix.*
- Skip entries when VIX > VIX3M (11% of days): Sharpe 0.71 -> 0.32 (07-15), 1.43 -> 1.01 (16-26). Skip when VIX > 30 (9% of days): 0.25 / 1.06.
- => MRD earns a big share of its money on panic days (backwardation / VIX > 30). Never add a "risk-off" filter to MRD. Explains why the 10 Dec missed signal mattered.

## Scorecard: MRD live-vs-rule check (12 Dec 2026, worker)
- bf_scorecard parses the engine's "MRD SYM: IBS .. RSI2 .. -> BUY/no" lines and recomputes the end-of-day rule (yfinance). Flags mismatches (bugs or late-day moves).
- First 4 live days (7-11 Dec): 12/12 symbol-days agree; live IBS/RSI2 within ~0.05 / 1 of end-of-day except 9 Dec (late rally, IBS 0.50 -> 0.88, still "no"). Engine data path looks correct.

## Crypto trend / dip on BTC, ETH (12 Dec 2026, worker) - FAIL - m3_crypto.*
- Costs 0.30%/side (Alpaca crypto taker + spread). Train 2015-20 picks SMA20 -> unseen 2021-26 BTC Sharpe 0.17 vs B&H 0.43; ETH 0.54 vs 0.53. MRD dip on crypto: Sharpe -0.4..-1.1. SMA50 good in test (0.85) only in hindsight, DD -59%. Not added.

## MRD exit variants (12 Dec 2026, worker) - keep live - m3_mrd_exit.*
- Live (next close unless re-signal): 0.65 / 1.36. Close>prev high (max 5d): 0.80 / 1.07; RSI2>70: 0.76/1.03; >SMA5: 0.71/1.03; fixed 3d 0.68/1.17; 5d 0.58/1.13.
- None beats live by 0.05 in both periods. A is better unseen (fit-period bias favours live in 16-26) -> candidate to re-check later, not switched.

## MRD dip rule on single stocks, top-5 lowest RSI2 (12 Dec 2026, worker) - FAIL - m3_mrd_stocks.*
- 0.05%/side. Unseen 239 names: Sharpe 0.26 / 0.12, alpha t 0.02 / -0.74. Live 107: 0.94 (05-15) / 0.17 (16-26). Dip effect = index ETFs only.

## Month-end rebalancing flow (SPY vs TLT month-to-date) (12 Dec 2026, worker) - WEAK - m3_rebal_flow.*
- Long SPY last 5 days of month if SPY MTD < TLT MTD: 2005-15 Sharpe 0.57 t 1.88; 2016-26 0.83 t 2.75. Conditional beats unconditional in 12/12 cells (+10..35 bp/month). Small, consistent. OPEN: combo test as idle-capital sleeve next to MRD+ROT.
- Combo (m3_rebal_combo.*): core MRD+0.5ROT + 0.5 flow sleeve: k=5 Sharpe 1.01->1.07 / 1.44->1.50 (passes preset rule) but k=3,6,7 neighbours gain only -0.03..+0.06 -> fragile. NOT added. Path closed.

## Short-vol SVXY in contango (VIX/VIX3M < 0.95) (12 Dec 2026, worker) - FAIL - m3_svxy.*
- 2012-18 Sharpe 0.90 (old -1x product), 2019-26 unseen -0.5x: 0.17, t 0.47. As 10-20% sleeve: core 1.50 -> 1.46/1.40 in 2019-26. Not added.

## MRD watch levels tool (12 Dec 2026, worker) - tools/mrd_levels.py, logs/mrd_levels.md
- Read-only: the 15:50 price below which RSI2 < 20 (engine formula) and the SMA200 per MRD ETF. tests/test_mrd_levels.py 4 PASS, in CI.
- 11 Dec data: QQQ 640.57 (SMA200 686), SMH 427 (527), XLK 156 (173) -> all BELOW SMA200: the RSI path is off; MRD can only buy via IBS < 0.3 now.

## MRD by trend regime (12 Dec 2026, worker) - keep live - m3_mrd_regime.*
- Pooled per trade-day: below SMA200 +27 bp (05-15) / +66 bp (16-26) vs above +2 / +19 bp. All 6 ETF x period cells positive below SMA200.
- Only-above-SMA200 version: Sharpe 0.64 -> 0.16 / 1.37 -> 1.08. The current bear regime (all 3 below SMA200) is MRD's best regime historically.
- SMA200 gate variants (m3_mrd_nosma.*): RSI path without gate 0.56/1.39, RSI path only below SMA 0.47/1.32, IBS only 0.55/1.29 vs live 0.65/1.36 -> keep live.
- Sizing by dip depth / regime (m3_mrd_sizing.*): best S2 +0.05/-0.07, S3 +0.04/-0.03 -> keep equal 1/3.

## Multi-asset trend (8 ETFs) as ROT replacement (12 Dec 2026, worker) - keep ROT - m3_tsmom.*
- Next to MRD: TSMOM 126d/252d 1/8 each 0.79/1.41 and 0.74/1.38; top1 of 8 0.85/1.31 vs live ROT 0.95/1.44 (2008-15 / 2016-26). Keep.

## Weekly dip rule for IBKR (12 Dec 2026, worker) - FAIL - m7_weekly_dip.*
- QQQ weekly IBS/RSI2 signals, 1-week hold, ~3-10 round trips/yr: Sharpe 0.07-0.48 even at 0.03% cost (QQQ B&H 0.59/0.85). Dip edge is daily only; no low-fee MRD for IBKR.

## ROT weight 0.5 vs 0.75 / 1.0 (12 Dec 2026, worker) - keep 0.5 - m4_rot_weight.*
- 0.75: 17.5%/29.4%, Sharpe 1.03/1.40, DD -22; 1.0: 19.8/29.9, 1.02/1.31, DD -26/-29 vs live 14.7/27.5, 1.01/1.44, -19/-20.

## MRD overnight vs next-day split (12 Dec 2026, worker) - keep live - m3_mrd_openexit.*
- Gross per year: overnight 6.0 / 10.5%, next-day intraday 5.3 / 14.7% (05-15 / 16-26). Exit at next open: Sharpe 0.13 / 0.54. Keep close->close.
- Scorecard now has a section "MRD watch levels for the next session" (mrd_levels.report(), try/except). Tests pass (mrd_levels 4, scorecard all).

## Year-end seasonals (Santa rally, mid-Dec to mid-Jan, small-cap January) (12 Dec 2026, worker) - FAIL - m3_yearend.*
- Santa faded after 2009 (SPY +0.35%, QQQ +0.09%). Mid-Dec->mid-Jan SPY +1.5/+1.8% vs +0.95% any 21d. IWM-SPY t 1.3. Too small.

## M4 yardsticks in today's regime (QQQ < SMA200) (12 Dec 2026, worker) - m4_regime_yardstick.*
- Core MRD+0.5ROT, starts below SMA200: 1 month p10 -4.0..-4.2 / median +1.3..3.0 / p90 +9.9..10.8%; 3 months median +4.3..7.6%. Beats QQQ in 43-61% of months. Judge after >= 3 months.

## QQQ during mega-cap earnings windows (12 Dec 2026, worker) - FAIL - m3_megacap_week.*
- In-window 6.3 / 7.2 bp/day vs out 4.3 / 7.8 (diff t 0.36 / -0.10). No timing edge.

## MRD entry by simple daily drop (12 Dec 2026, worker) - keep live - m3_mrd_dropentry.*
- Down >= 1% / 1.5%: 0.25/0.61, 0.23/0.64; live OR drop: 0.56/1.19; live AND down 0.5%: 0.45/1.14 vs live 0.65/1.36. IBS is the key, not the size of the drop.

## VIX-spike reversal sleeve (12 Dec 2026, worker) - FAIL - m3_vixspike.*
- VIX > 1.2x 10d avg -> QQQ 5d: alone 0.26/0.30; core + sleeve 0.94-0.97 / 1.29-1.35 vs 1.01/1.44. MRD already covers panic days.

## Engine fix: PEAD hold counts real trading days (12 Dec 2026, worker)
- Bug: pead_exits counted engine RUNS, so missed days (workflows off since 12 Dec, late crons) would stretch the 40-day hold.
- Fix: held_tdays(since) from the Alpaca calendar; days = max(counter+1, calendar days); falls back to the counter on any error; never lowers it.
- tests/test_pead_missed.py 6 PASS (in CI); all 27 local tests pass (test_kill_stale skipped locally: network). MRD exits need no fix (max_hold 1 -> exits on the next run anyway).

## IBS short side (fade bear rallies) (12 Dec 2026, worker) - WEAK - m3_ibs_short.*
- Short IBS>0.9 & <SMA200: 0.47 / 0.28 alone; core +0.05 / +0.02 as 0.33 sleeve. Any trend: 0.13 / -0.29. Not added. (pead_week.py now runs from any folder.)

## MRD in the dot-com crash 2000-04 (12 Dec 2026, worker) - RISK WARNING - m1_dotcom.*
- New unseen period: 2000-02 Sharpe 0.04, -3.4%/yr, max DD -36% (-41% at 0.06%); 2002 -23%; 2003-04 Sharpe 1.52. QQQ -83%.
- The -19% DD of 2005-26 is not the worst case. Budget -35..-40% for MRD alone in a grinding bear. M7 kill-switch idea: stop MRD at -25% paper DD.
- With ROT (proxies VUSTX + gold futures, validated on 2006-15: 0.97): core 2000-02 +1.9%/yr, DD -31.5%; 2000-04 +8.9%/yr vs QQQ -15%/yr. Worst-case core DD ~-30%. (m1_dotcom_rot.*)

## MRD kill switch (12 Dec 2026, worker) - FAIL - m4_killswitch.*
- Equity>SMA100 filter: 0.09 / 0.21 / 0.96 vs live 0.35 / 0.65 / 1.36 (2000-04 / 05-15 / 16-26), DD not better. Pause at -15% DD: DD -35 vs -36%, Sharpe lower. Drop the kill-switch idea; manage risk by position size.
- Exit variants on 2000-04 too (m3_mrd_exit_3p.*): A -0.03, B +0.02, C -0.05, D +0.10 (but -0.19 in 16-26). Exit A path CLOSED; keep live exit.

## Option D in the dot-com crash (12 Dec 2026, worker) - m7_dotcom_optd.*
- Proxies VUSTX/GC=F/VFISX (2005-15 check Sharpe 0.90 vs real 0.99). 2000-02: D +1.0%/yr, DD -11% (Nasdaq -83%, vol-managed Nasdaq alone -37%). 2000-04 +2.8%/yr.

## ROT weekly vs monthly decisions (12 Dec 2026, worker) - keep monthly - m4_rot_freq.*
- Weekly: 0.93 / 1.44 vs monthly 1.01 / 1.44. No gain.

## Country ETF momentum (16 countries, top 3) (12 Dec 2026, worker) - FAIL - m3_country_mom.*
- Sharpe 0.40-0.60, excess vs EW t -0.79..0.79, DD -36..-49%.

## Pair (relative dip) reversal QQQ/SPY, SMH/QQQ, XLK/SPY, IWM/SPY (12 Dec 2026, worker) - FAIL - m3_pair_rev.*
- All pairs Sharpe 0.03 / 0.03. Dip effect is market-wide, not relative.

## Option D preview for the 31 Dec rebalance (12 Dec 2026, worker)
- Data to 11 Dec: QQQ 21d vol 41% -> Nasdaq part 18% (30 Nov: 16%); TLT 126d -2.4%, GLD -11.8% -> rotation stays in money market.
- Change vs 30 Nov target is 2 pts < 10-pt band -> no IBKR ticket expected at end-Dec unless vol drops below ~25% or TLT/GLD momentum turns positive.

## Sector momentum monthly (9 SPDR, top 3) (12 Dec 2026, worker) - FAIL - m3_sector_mom_monthly.*
- Excess vs EW t -1.33..0.28 in 2000-04 / 05-15 / 16-26. Sector and country rotation both dead.

## MRD rule on SPY/DIA 1994-2004 (12 Dec 2026, worker) - WEAK - m1_spy_1990s.*
- SPY 0.50 / 0.31, DIA 0.12 / 0.36 (1994-99 / 2000-04, 0.03%). MRD edge is time-varying: weak pre-2005, OK 05-15, strong 16-26. Plan on 05-15-like results.

## Core shadow from EOD data (12 Dec 2026, worker) - tools/core_shadow.py
- MRD + 0.5 ROT from daily closes since 14 Dec (rules frozen = live config, no PEAD), in the nightly scorecard. Keeps a forward record even when the engine does not run (all workflows off now) and shows execution gaps vs the real paper equity.
- Back-check 2 Nov - 11 Dec 2026: +0.5% (+261 USD on 50k) vs QQQ -6.0%, max DD -10.5%.
- tests/test_core_shadow.py 7 PASS, in CI.
- Each worker run (while ledger.yml is off): run python tools/bf_scorecard.py and commit logs/bf_scorecard.md so the shadows stay current.

## Options-expiration week (12 Dec 2026, worker) - FAIL - m3_opex.*
- SPY in-week minus out: t 0.76 / 0.34 / -1.85 (1994-04 / 05-15 / 16-26); QQQ ~0 / -1.47. Effect gone, recently reversed.

## MRD per year 2000-2026 (12 Dec 2026, worker) - m1_rolling.*
- Rolling 3y Sharpe end-2026 1.01 (range 0.38-2.04). 2025 +30%, 2026 YTD +18% vs QQQ +4.6%. Losing years: 2002 -20%, 2015 -6%, 2005 -2%. Not fading (but 16-26 is fit period).

## MRD on Xetra Nasdaq-100 ETFs (EXXT/EQQQ/SXRV.DE) (12 Dec 2026, worker) - FAIL - m7_xetra_mrd.*
- 2016-26 Sharpe -0.08..-0.13 even at 0.03%/side (Xetra closes mid US session). MRD only on US closes.

## M6: MRD in a futures eval (12 Dec 2026, worker) - FAIL - m6_eval_mrd.*
- Evals must be flat at 15:55 -> only the next-day part of MRD. MNQ sim, Topstep-style rules, 10 days: pass 1-2% (2016-26) vs 7-9% for "long every day". No MRD-based eval; do not buy another eval.

## M7 note: MRD via MNQ micro futures at IBKR (12 Dec 2026, worker) - math only
- Futures trade at the US close and overnight (no KID problem for EU clients, usually). Cost ~1 USD/side per MNQ on ~52k USD notional (NQ ~ 41 x QQQ 640 x $2) = ~0.002%/side -> fees no problem.
- But 1 MNQ = ~52k USD exposure. MRD runs 1/3 per ETF -> needs ~150k account for one MNQ per leg at 1x, or ~50k for a QQQ-only leg. 1,000 EUR: impossible (52x leverage).
- Open path for later (account >= ~50k): MRD on QQQ only via 1 MNQ.

## M7 note: MRD via IBKR Nasdaq-100 index CFD (IBUST100) (12 Dec 2026, worker) - web check
- IBKR (Ireland) index CFD US Tech 100: commission 0.010% of value, min USD 1.00/order, multiplier 1; trades 09:30-16:00 ET liquid hours (so a near-close entry is possible); overnight financing benchmark +/- 1.5%.
- Smallest lot = 1 x index level (~26k USD now) -> not possible with 1,000 EUR. At >= ~26k: cost ~0.01% + spread per side and ~1.8%/yr financing drag (held ~1/3 of days) -> MRD (QQQ leg) would be cost-viable. Later path, not now.
- Sources: https://interactivebrokers.ie/en/pricing/commissions-cfd-index.php , https://www.interactivebrokers.com/support/faq/content/equity-index-cfds-facts-q-1353322385

## Credit-spread timing (HYG/IEF > SMA -> QQQ else IEF, monthly) (12 Dec 2026, worker) - FAIL - m3_credit_timing.*
- 2008-15 Sharpe 0.76-1.15 (2008 escape); 2016-26 0.70-0.89, DD -40..-45%, alpha t 0.7-1.5. Not robust; worse DD than QQQ lately.

## M7: Nasdaq unhedged vs EUR-hedged for Felix (12 Dec 2026, worker) - m7_hedge.*
- Unhedged (EUR): 12.4%/17.6%, Sharpe 0.62/0.82, DD -47/-31. Hedged proxy: 10.5/15.5, 0.59/0.76, DD -52/-36. Keep unhedged UCITS (USD cushions crashes, no hedge cost).

## M7: fee math for regular IBKR buys (12 Dec 2026, worker) - m7_dca_fees.*
- ~1.40 EUR/order. Best: 50 EUR/mo -> buy quarterly (1.4% drag); 100-200 -> every 2 months (0.6-1.0%); 500 -> monthly (0.3%). Monthly 25-50 EUR orders cost 2.8-5.6%. Orders >= 150-300 EUR, one ETF per order.

## M7: min-vol ETFs as IBKR core (12 Dec 2026, worker) - NO - m7_minvol.*
- USMV/SPLV 2020-26: 8.0/5.8%/yr, Sharpe 0.56/0.41, DD -33/-36% vs SPY 13.5%, 0.73, -34%. Low-vol factor did not protect lately.

## M7: option D vol target 15/20/25% (12 Dec 2026, worker) - keep 15% - m7_optd_voltarget.*
- 50/50: 25% target +1.2/+1.7%/yr, Sharpe 1.00/0.89 vs 0.99/0.85 (2005-15/2016-26), but dot-com 2000-02 DD -27.8% vs -11%. Keep 15%.

## Earnings-announcement premium (buy 6d before, sell 2d before) (12 Dec 2026, worker) - FAIL - m3_earn_premium.*
- 107 + 239 names: +0.13 / -0.32 / +0.07% (live), +0.14 / -0.21 / +0.08% (unseen) per event vs QQQ after cost. No edge.

## Idle-cash fill with QQQ/SPY (12 Dec 2026, worker) - keep cash - m4_idle_fill.*
- F1 QQQ if >SMA200: 1.03/1.31 (DD -24 in 16-26); F2 SPY: 0.93/1.40; F3 QQQ always: 0.91/1.07 vs core 1.01/1.44. No.

## MRD universe leave-one-out (12 Dec 2026, worker) - m1_universe_loo.*
- QQQ alone: Sharpe 0.79 / 0.63 / 1.24 (2000-04 / 05-15 / 16-26), DD -29/-17/-16 -> steadiest. SMH, XLK alone: DD ~-50% in 2000-04. Paper universe unchanged.

## MRD parameter map incl. 2000-04 (12 Dec 2026, worker) - m1_param_map.*
- IBS 0.2-0.4 x RSI2 10-30: all positive; 2000-04 0.18-0.51, 2005-15 0.61-0.75, 2016-26 1.15-1.38. Live point is mid-plateau -> not overfit to the parameters.

## Alpaca live for a German resident - web re-check (12 Dec 2026, worker) - still OPEN
- EEA passporting (July 2026, WealthKernel Spain, CNMV) is B2B for broker partners, not direct retail.
- The non-US live page: onboarding by country of tax residence + W-8BEN, commission-free US-listed securities, $30k minimum lifted; no country list, no word on US ETFs/PRIIPs for EU residents.
- => Only Alpaca support can answer. One-line question for Felix (only after the paper test passes): "Can a German tax resident open an individual live account and buy US ETFs like QQQ?"
- Sources: https://alpaca.markets/blog/alpaca-completes-eea-passporting-to-29-countries-expanding-access-to-regulated-investment-services-across-europe.md , https://alpaca.markets/learn/live-trading-account-non-us

## M7: which Nasdaq-100 UCITS tracks best (12 Dec 2026, worker) - m7_ucits_tracking.*
- Gap vs QQQ in EUR per year (5y / 8y): LYMS -0.11 / -0.25 (best), XNAS -0.18 / n.a., SXRV -0.29 / -0.32, EQQQ -0.28 / -0.29, EXXT -0.42 / -0.44, NQSE (EUR-hedged) -3.99 / -3.53. Keep LYMS.

## M7: option D UCITS legs vs US proxies (12 Dec 2026, worker) - m7_ucits_optd.*
- 5y in EUR: 20+yr Treasury (IS04 stand-in for SXRC) +0.35%/yr vs TLT, corr 0.977; 4GLD +0.25%/yr vs GLD, corr 0.973; XEON +2.2%/yr. US-proxy backtests valid. SXRC not on Yahoo: confirm the symbol in IBKR.

## TQQQ / 3x Nasdaq with SMA200 filter (12 Dec 2026, worker) - DANGEROUS - m3_tqqq_sma.*
- Synthetic 3x incl. financing: 3x>SMA200 2000-04 -26.8%/yr, DD -95%; 2005-15 DD -64%; 2016-26 31%/yr but DD -57%. Sharpe never above QQQ. Never.

## NEXT for the following worker runs (written 12 Dec 2026 15:52 Berlin)
- Workflows are still disabled_manually (only tests.yml active). Do not enable; Needs Felix. Each run: python tools/bf_scorecard.py, commit logs/bf_scorecard.md (core shadow + option D shadow start 14 Dec).
- Tue 15 Dec: ORCL PEAD candidate (gap >= 5% held + beat?) - check by hand from daily data if the engine is off; log what the engine WOULD have done.
- After 19 Dec: eval over -> list eval workflows/tasks for Felix to remove (M2), no action by worker.
- Research space for daily ETF anomalies is largely exhausted (~40 families). Better use of time: forward-test monitoring, IBKR deliverables when Felix sets up Flex (M5), and only genuinely new data sources (e.g. FOMC dates, short interest) if available.

## Pre-FOMC / FOMC-day drift (12 Dec 2026, worker) - FAIL - m3_fomc.*, fomc_dates.csv (175 dates)
- SPY FOMC day vs other days: t 2.55 (2005-11, paper sample) -> 0.48 / 0.30 (2012-19 / 2020-26). QQQ 2.73 -> 0.67 / 1.22. Decayed after publication.

## PEAD shadow from EOD data (12 Dec 2026 pm, worker) - tools/pead_shadow.py, tests/test_pead_shadow.py (8 PASS, in CI)
- Same rules as the engine (gap >= 5%, close > open, beat, 10%, max 5, 40d), entry at the close; in the nightly scorecard from 14 Dec.
- Back-check 2026 YTD (m4_pead_shadow_backcheck.md): 18 trades (16 closed), +1,404 USD on 50k, mean excess vs SPY +2.13%/trade. H2 2026 alone: 8 trades, -291 USD, -0.32%/trade. ~1.5 entries/month (not 2-4).

## M4 decision rule (12 Dec 2026 pm, worker) - m4_decision_rule.*
- Bootstrap of unseen 2005-15 core days: after 12 months a dead strategy still shows Sharpe > 0.8 in 18% of paths (live: 61%). Paper test = execution check only.
- Fixed rule: mid-March 2027 PASS if slippage <= 5 bp, live/EOD agreement >= 90%, drawdown inside the 5% band (-12.5% 3m / -15.7% 6m / -19.7% 12m). Break the band -> stop & review.

## Halloween / Sell in May (12 Dec 2026 pm, worker) - FAIL - m7_halloween.*
- Winter-summer t SPY 1.21 / 0.94 / -0.24, QQQ 0.25 / 0.04 / -0.55 (1994-04 / 05-15 / 16-26). 2016-26 Halloween SPY 6.5%/yr vs hold 13.8%. Not for IBKR.

## Dip-timed savings buys (12 Dec 2026 pm, worker) - NO GAIN - m7_dip_dca.*
- First IBS<0.3/RSI2<20 day in the 1/2/3-month block vs the first day: -44..+50 bp, |t| <= 1.1, mostly negative 2005-26. Buy on a fixed day.
- Side check: yfinance EPS surprise missing for 5 of 1,279 releases 2024-26 (0.4%) -> PEAD data gaps negligible.

## MRD volume filter (12 Dec 2026 pm, worker) - FAIL - m3_mrd_volume.*
- High-vol-only Sharpe 1.04 / 0.41 / 1.02, volume sizing 0.81 / 0.55 / 1.20 vs live 0.41 / 0.65 / 1.36 (2000-04 / 05-15 / 16-26). Helps only in the dot-com crash. Keep live.

## PEAD filters + sizing tilt (12 Dec 2026 pm, worker) - LIVE ON PAPER - pead_filters*.md
- 4 filters fixed in advance (SPY>SMA200, gap>=10%, surprise>=10%, QQQ 20d<0). Only gap>=10% (B) and surprise>=10% (C) beat their complement in all 3 periods on both the 107 live and 246 unseen names. QQQ falling (D) hurts in 2020-26 (t -2.4).
- B-or-C ("strong"): unseen 246 +1.91%/40d (t 3.6, 693 ev) vs weak +0.27% (325 ev); live 107 +3.64 vs +1.56; weekly-clustered diff t 1.93 / 2.15. Mild snooping (B|C chosen after B, C seen).
- Engine: pead.weight() -> strong 10%, weak 5% (config w_weak/strong_gap/strong_sp; default = no change). Tests: test_pead (5 new), smoke test checks the 5% AAPL size. All CI tests pass locally. Shadow uses the same sizing (2026 YTD +1,433 USD).

## Widen PEAD to 246 unseen names, strong events only? (12 Dec 2026 pm, worker) - pead_strong_wide.md, pead_widen_sim.md
- Unseen strong: +2.61 / +1.82 / +1.24% per 40d (clustered t 3.42 / 1.91 / 1.01), pooled t 3.62.
- Capacity sim (max 5 open): +0.4..+0.7%/yr extra vs paper now in all 3 periods. Small; not added (246 extra earnings fetches at 15:50 = engine timing risk). Open path.

## ROT + dollar (UUP) / EFA / IWM candidates (12 Dec 2026 pm, worker) - keep live - m3_rot_uup.*
- Engine Sharpe 08-15 / 16-26: live 0.95 / 1.44; +UUP top1 0.90 / 1.54; +UUP top2 0.94 / 1.50; +EFA/IWM 0.82 / 1.46. None +0.05 in both.

## peadw sleeve LIVE ON PAPER (12 Dec 2026 pm, worker) - correction to the 'not added' note above
- Timing worry was wrong: earnings load happens once at job start (>= 14:07 NY) and is now parallel (346 names ~61 s, was 107 names ~60 s).
- Pre-set rule of pead_widen_sim.py (better in all 3 periods) PASSED -> added: kind pead, id peadw, 239 names, w_weak 0 (strong only), shares max_open 5 with pead (live names first).
- Engine: load_pead merges all pead sleeves; shared max_open; bar_syms(): 5-min bars only for non-PEAD names + PEAD names with a fresh release + held (was all 107 every 5 min). tests/test_pead_wide.py 11 PASS, in CI; all CI tests pass locally.
- Shadow 2026 YTD with both sleeves: 21 trades, +1,930 USD on 50k, +3.4% vs SPY per trade (pead only: 18, +1,433).

## PEAD exits (12 Dec 2026 pm, worker) - keep 40d - pead_stop.*
- Gap-fill stop / pre-earnings-close stop / +15% take profit: none better in all 3 periods. Current sleeve (pead+peadw, tilt): Sharpe 0.57 / 1.48 / 0.68, alpha t 1.4 / 2.6 / 0.6 (2004-12 / 13-19 / 20-26).

## Whole engine with new PEAD; SPY hedge for PEAD (12 Dec 2026 pm, worker) - m4_engine_full.*, m4_engine_hedge.*
- core vs core+PEAD Sharpe: 1.16/1.03, 1.02/1.44, 1.52/1.47 (2005-12 / 13-19 / 20-26); CAGR 18.5/23.0, 11.1/22.5, 34.3/42.6; PEAD adds beta ~0.3, corr 0.35. Engine months: p10 -3.1%, median +2.1%, p90 +7.8%, 71% up.
- PEAD hedged with short SPY: 1.19 / 1.39 / 1.61 vs current 1.03 / 1.44 / 1.47 -> fails one period by 0.05, not changed; better DD. Open path.

## PEAD strong-only for the 1k IBKR account (12 Dec 2026 pm, worker) - FAIL - m7_pead_ibkr.*
- K=2-3 slots, 0.25%/side: CAGR 15-16% (SPY 10.4%), Sharpe 0.70-0.73, alpha t ~2.0 over 2004-26, but DD -46..-50% and 2020-26 Sharpe 0.62-0.70 < SPY 0.73. Next-open entry ~= close entry.

## PEAD survivorship check (12 Dec 2026 pm, worker) - pead_surv.*
- Any-day 40d excess of today's large caps: +0.1..1.6% (survivorship). Strong events after that: +2.3/3.9/2.6% (107), +0.8/1.1/1.1% (239), steady. Weak on 239 negative 2013-26 -> peadw strong-only confirmed.

## PEAD slots 5/7/10 (12 Dec 2026 pm, worker) - keep 5 - pead_slots.*
- Engine Sharpe 5: 1.03/1.44/1.47; 7: 1.08/1.47/1.35; 10: 1.11/1.52/1.25 (2005-12 / 13-19 / 20-26). More slots fail 2020-26.

## Beat but gapped down (12 Dec 2026 pm, worker) - FAIL - pead_gapdown_beat.*
- Gap <= -5% with EPS beat, 40d: edge after survivorship baseline ~0 (pooled t -0.6..0.6), sign flips by period, both universes.

## Gap held vs faded (12 Dec 2026 pm, worker) - keep 'held' - pead_held.*
- Strong held vs strong faded, edge after baseline: 107 2.3/3.9/2.6 vs 1.6/0.4/0.7; 239 0.8/1.1/1.1 vs 1.7/0.2/0.2. Keep the held condition.

## NEXT for the following worker runs (written 12 Dec 2026 18:30 Berlin)
- Paper config now: MRD + PEAD (107, tilt 10/5%) + peadw (239, strong only, shared 5 slots) + ROT. Workflows still disabled -> Needs Felix.
- Each run: python tools/bf_scorecard.py (now with PEAD shadow + M4 band), commit logs/bf_scorecard.md.
- From Tue 15 Dec: check ORCL (and 17-18 Dec: LEN, ACN, CTAS, KMX, GIS, MU, NKE, DRI) in the PEAD shadow; pead_watch_dec.md.
- Price cache for PEAD research: rebuild with the download in m7_pead_ibkr / pead_stop docs (/tmp/claude-0/pead_oc.pkl from yfinance, 347 tickers, ~1 min).
- Open: PEAD SPY hedge (m4_engine_hedge.md), Alpaca live for DE resident, IBKR KID check (Felix).

## Late PEAD entries + engine catch-up (12 Dec 2026 pm, worker) - LIVE ON PAPER - pead_late.*
- Entry 1 day late keeps most of the strong edge (after baseline): 107 2.2->1.7, 3.8->2.8, 2.5->1.8; 239 0.7->0.6, 1.0->0.2, 1.0->0.9. Weak events: not worth it late.
- Engine: pead_catchup(): if the engine did not run on the previous trading day (no ledger day) and that day was the reaction day, judge it on that day's daily bar and buy today, strong only (10%). Config key p.catchup (default on). tests/test_pead_catchup.py 8 PASS, in CI. Matters because crons fired late/never on several days.

## Second check of today's engine diff (12 Dec 2026 19:00 Berlin, worker)
- Read the full bf_live.py / pead.py diff since 106a133: no bug found. Edge cases accepted: (1) if the engine ran the reaction day but died before its end-of-day report (no ledger day), catch-up may buy a strong event that was rejected at 15:50 but held at the close (EOD rule); a position bought that day is never doubled (ledger open_daily -> skipped). (2) First run after weeks off: catch-up only looks one trading day back.
- All CI tests pass locally and on GitHub (Bot tests green on each push).

## PEAD strong-cut map (12 Dec 2026 pm, worker) - keep 10/10 - pead_strong_map.*
- Gap cut 7/10/15 x surprise cut 5/10/20: unseen strong edge after baseline positive in all 27 cells (+0.4..+1.8%). Not a lucky pick.

## PEAD 5 slots fractional at IBKR (12 Dec 2026 pm, worker) - FAIL - m7_pead_ibkr5.*
- 0.5%/side: 2004-26 10.3%/yr, Sharpe 0.56, alpha t 0.8; 2020-26 Sharpe 0.37 (SPY 0.73). 0.25%/side: 0.66 overall, 0.46 in 2020-26. Not for real money.

## WARNING: core already in record drawdown (12 Dec 2026 pm, worker) - m4_band_check.*
- EOD back-check Jul-Dec 2026: core -11.4%, max DD -20.0% (worst of 2005-26; band -15.7% broken). Losses from SMH/XLK dips; QQQ leg positive; ROT in cash. Whole engine shadow incl. PEAD since 1 Jul: -9.7%, DD -22.1%.
- Scorecard now prints one 'engine shadow' line (core + PEAD from EOD data); tests added.

## MRD in long bears (12 Dec 2026 pm, worker) - FAIL - m3_mrd_longbear.*
- No-entry after > 120 days below SMA200: Sharpe 0.25 / 0.52 / 1.35 vs 0.35 / 0.65 / 1.36. 2026 H2 losses were above-SMA dips at the top (SMH -43 bp/day, XLK -37); below-SMA dips +25..+75 bp.

## Option D back-check Jul-Dec 2026 (12 Dec 2026 pm, worker)
- optd_shadow from 1 Jul: -7.2% vs QQQ -12.9%, max DD -8.5% (paper core: -11.4%, DD -20%). The IBKR candidate held up better than the paper core in this sell-off; now 16% Nasdaq / 84% money market.

## Dividend-month premium (12 Dec 2026 pm, worker) - FAIL - m3_div_month.*
- 293 large-cap payers, predicted ex-div month vs all payers: +0.05 / -0.16 / -0.06 %/mo (t 0.7 / -2.8 / -0.8).

## PEAD third sample: 47 high-vol names (12 Dec 2026 pm, worker) - NO EDGE - pead_third.*
- 191 strong events 2010-26: edge after any-day baseline -0.2% (t 0.4), median -4.1%. PEAD strong rule = large caps only. No change.

## PEAD third sample: 80 mid/large caps (12 Dec 2026 pm, worker) - pead_third_lc.*
- Strong +1.28% (t 1.5, n 255), weak -1.05% after baseline. Same shape as peadw's 239 -> supports strong-only; not added (t < 2).

## PEAD on German large caps (12 Dec 2026 pm, worker) - FAIL - m7_pead_dax.*
- 63 DAX/MDAX names, 31 events 2014-26: edge -3.4% per 40d (t -2.0), strong -4.9%. Portfolio ~0. No EUR-stock PEAD for IBKR.

## M7: MRD via a US mega-cap stock basket at IBKR (12 Dec 2026 pm, worker) - ROUTE FROM ~5k USD - m7_mrd_basket.*
- QQQ signal, basket execution. 0.05%/side: B4 Sharpe 0.54/1.09, B7 0.68/1.33 (05-15/16-26) ~ QQQ-MRD 0.63/1.24. 0.10%: B7 0.38/1.04. 0.25%: loses.
- IBKR Ireland tiered US stocks: 0.0035 USD/share, min 0.35 USD (web-checked). -> ~0.05%/side from ~5k USD; 1k EUR ~0.23% = no. IBKR has MOC orders. Needs automation (~350 orders/yr).

## M7 basket MRD, point-in-time top-4 (12 Dec 2026 pm, worker) - PASS at <= 0.05%/side - m7_mrd_basket_pit.*
- 2005-26 Sharpe 0.97 / 0.84 / 0.51 at 0.03 / 0.05 / 0.10%/side (t 4.5 / 3.9 / 2.4); 2010-14 weak. Survivorship-reduced. Real-money route needs >= ~5k USD at IBKR tiered + automation; forward shadow in the scorecard (tools/basket_shadow.py).

## Basket MRD at ~1k EUR (12 Dec 2026 pm, worker) - FAIL - m7_mrd_basket_small.*
- 2005-26 Sharpe: 1 stock 0.62, 2 stocks 0.44, 4 stocks 0.38 at realistic 1k costs. Route starts at ~5k USD.
- Per year (m7_mrd_basket_years.md): 5 losing years of 22, beats QQQ in 8/22; 2008 +27.7% (QQQ -41.7), 2022 +1.3% (QQQ -32.6); 2026 YTD -5.6%.

## M7: option D + basket MRD for 5-10k (12 Dec 2026 pm, worker) - m7_optd_basket.*
- 10k: mix Sharpe 0.95 / 1.27, DD -11 / -13.5 vs D alone 1.05 / 1.00 (2005-15 / 2016-26). corr 0.28-0.37. Plan for >= 10k.

## Basket route as a paper-engine sleeve? (12 Dec 2026 pm, worker) - NOT added (reasoned)
- Built a 'signal symbol' option for MRD (trade AAPL/MSFT/AMZN/GOOGL on QQQ's signal), then reverted: the engine keys positions by symbol and these 4 names are also PEAD names (one sleeve would block the other), and 15:50-vs-close slippage is already measured on the QQQ/SMH/XLK MRD fills. Forward record of the route = EOD basket shadow in the scorecard. Revisit if Felix gets near ~5k USD.

## Tax-loss reversal Dec->Jan (12 Dec 2026 pm, worker) - FAIL - m3_taxloss.*
- Losers +4.1% (t 2.2) but winners +4.35% and survivorship bias -> no specific edge.

## NEXT (written 12 Dec 2026 20:47 Berlin, worker; supersedes 18:30)
- Paper: MRD + PEAD (tilt) + peadw (strong only, shared 5 slots, 1-day catch-up) + ROT. Workflows still off (Needs Felix).
- Scorecard sections: core/PEAD/engine/basket/option D shadows + M4 band + next-8-days earnings. Run it each worker run and commit.
- WARNING context: core in record drawdown since Jul 2026 (-20%). Do not tune rules on this; M4 rule from 14 Dec.
- Real-money ladder (M7): 1k EUR = option D; >= ~5k USD = basket MRD (IBKR tiered, tools/basket_ticket.py); >= 10k = 50/50 mix.
- Open ideas: PEAD SPY hedge (near miss), basket automation via IBKR API (after paper/forward proof), check PEAD shadow trades 15-22 Dec.
- PEAD price cache: /tmp/claude-0/pead_oc.pkl from yfinance (see m7_pead_ibkr.py header) - rebuild if missing.

## PEAD beat-streak filter (13 Dec 2026, worker) - FAIL - pead_streak.*
- prev report beat: diff t 0.96/0.28/-1.47 (107), -1.30/-0.29/0.37 (239). prev report also a trigger: 107 positive (t 1.76 pooled) but 239 negative (-0.41). No filter.

## Treasury month-end sleeve 'tme' (13 Dec 2026, worker) - PASS as diversifier -> LIVE ON PAPER - m3_tlt_monthend*.*
- Rule fixed in advance: hold long Treasuries the last 3 trading days of each month (index-extension flow). TLT window mean 10.8/14.4/10.2 bp/day vs 3.0/-0.3/-1.5 other days (2003-08/09-15/16-26), diff t 1.46/2.27/2.65; IEF diff t 1.4/2.2/4.1.
- Alone: TLT Sharpe 0.72/0.79/0.62 (fails the 0.8 standalone bar), 22 of 24 years positive (2022 +1.6% while TLT -31%), corr with core ~0.05.
- Next to MRD + 0.5 ROT (variant rule +0.05 Sharpe in both periods): w 0.5 TLT 1.01->1.14 (2006-15), 1.44->1.50 (2016-26) PASS; w 0.25 +0.07/+0.03; window 2-5 days all +0.13..0.15 in 2006-15, +0.02..0.09 in 2016-26.
- Engine: kind tom with pre=4, post=0 (new: post<=0 = exit on the last trading day of the same month). Symbol VGLT (corr 0.98 with TLT, same window stats 2010-26) so it never clashes with ROT's TLT. w 0.5, last in config (gross cap shrinks it first). tests/test_tme.py (17 checks) in CI; smoke + peadw tests updated. First trade: Mon 28 Dec 2026 15:50, exit Thu 31 Dec.
- 13 Dec: core_shadow.py prints a separate 'TME shadow' line (finished months only; M4 band unchanged = frozen core). tests in test_core_shadow.py. Back-check Jun-Nov 2026: -2.7% on 50k (2026 is one of the 2 losing years of 24) -> honest caveat; keep, judge after 12+ months.
- 13 Dec: month-end window on 8 more bond ETFs (m3_bond_monthend_wide.md): window > other days everywhere; diff t 2008-15/2016-26: AGG 3.6/3.6, BND 2.9/3.6, TIP 2.4/3.5, IEF 2.3/4.1, LQD 1.2/2.7, SHY 4.2/4.9 (tiny bp), HYG/EMB/MUB weaker (credit/munis not in the Treasury index). Pattern fits index-extension flow -> supports tme being real, not luck. No change to the sleeve (VGLT 0.5).
- 13 Dec M7: tme at IBKR (m7_tme_ibkr.md): 1k EUR net ~0 (fees 25 bp + spread 10 bp vs ~35 bp gross per month); from ~5k EUR +1.8%/yr. EU listings close before the US month-end flow. Paper only.

## Commodity roll window short (13 Dec 2026, worker) - FAIL - m3_roll_window.*
- Short USO/UNG/DBC/DBO/GSG on business days 5-9: 2008-15 ~0, 2016-26 window days are BETTER (diff t +0.8..+1.8), short loses (Sharpe -0.4..-0.75). Dead.

## Whole engine with tme (13 Dec 2026, worker) - m4_engine_tme.*
- Sharpe before -> now: 1.03->1.14 (2005-12), 1.44->1.56 (13-19), 1.47->1.49 (20-26); DD unchanged (-22.5/-20.4/-25.8). Monthly p10 -3.1%, median +2.3%, p90 +8.1%, 69% up. tme per year ~+1..2% of the account, 2026 -2.0%.
- PEAD price cache rebuilt at /tmp/claude-0/pead_oc.pkl (347 tickers, Open+Close).

## FX month-end hedge flow (13 Dec 2026, worker) - FAIL - m3_fx_monthend.*
- UUP last 3 days, short if SPY up MTD else long: 2008-15 Sharpe 0.69 (t 1.96), 2016-26 -0.11. Faded.

## Bond mid-month coupon window (13 Dec 2026, worker) - FAIL - m3_bond_midmonth.*
- Days 14-17 vs other (ex month-end): t ~2.0-2.1 in 2008-15, 0.3-0.6 in 2016-26 for TLT/IEF/AGG. Faded; not added.
- 13 Dec: tme catch-up (p.catchup, only for post<=0): missed entry day -> buy on day -3 or -2, never the last day; ledger tom_month[sid] blocks a 2nd trade per month. 9 new checks in tests/test_tme.py; all CI tests pass locally.

## FOMC day in bonds/gold (13 Dec 2026, worker) - WEAK - m3_fomc_bonds.*
- FOMC-day mean above other days in 9/9 cells but diff t 0.0-2.1 (TLT 0.03/1.07/1.70, IEF 0.70/0.78/2.07, GLD 0.2-0.9). ~8 days/yr -> <0.6%/yr at 50%. Not added.

## tme placebo (13 Dec 2026, worker) - m3_tme_placebo.*
- Same TLT 0.5 sleeve on 9 other 3-day windows: dSharpe -0.21..+0.09 (2006-15), -0.15..+0.03 (2016-26); month-end +0.13/+0.06 is best in both. Not just 'more bonds'. Month-start days 1-5 are the worst (possible reversal; not tested as a short, would be a new search).

## Bond month-start weakness (13 Dec 2026, worker) - FAIL - m3_bond_monthstart.*
- Days 1-3 vs other: TLT t -2.95/-3.20 (03-07/08-15) but +0.55 in 2016-26; all 6 ETFs flip positive in 2016-26. Gone; no short sleeve.

## Month-end window on non-bond assets (13 Dec 2026, worker) - m3_monthend_cross.*
- SPY/QQQ/IWM/GLD/UUP/DBC/EFA: diff t -1.4..+1.5, no consistent sign; only rate-sensitive VNQ positive in both (1.4/1.5). The tme effect is bond-specific -> fits index-extension flow.
- 13 Dec: tests/test_monthend_smoke.py = real config through 28/29/31 Dec with a fake broker: tme buys VGLT 28 Dec, holds, sells 31 Dec; ROT decides on 31 Dec; no exceptions. In CI.

## tme in refunding months (13 Dec 2026, worker) - no sizing change - m3_tme_refunding.*
- Feb/May/Aug/Nov window slightly bigger in 6/6 cells (TLT 46 vs 34, 40 vs 26 bp) but diff t 0.07-0.64. Keep flat 50%.

## tme outside the US (13 Dec 2026, worker) - CONFIRMS - m3_tme_intl.*
- Window > other days in 12/12 cells: BNDX t 0.4/2.4, BWX 1.0/1.4, IGOV 1.8/1.3, Xetra EUR bond ETFs EUNH 0.7/2.4, EXHE 3.1/2.0, IS0L 2.7/2.5 (2008-15/2016-26). Global index-extension flow; per-day size small (2-7 bp) -> EUR version still too small for IBKR fees at 1k.

## Post-split drift (13 Dec 2026, worker) - FAIL - m3_split_drift.*
- 297 forward splits on the 346 large caps, buy ex-date close, 40d: edge after any-day baseline -0.75/-0.98/-3.26% (04-12/13-19/20-26), pooled t -2.3. Splits now come after run-ups and lag. Dead.

## Dividend-increase drift (13 Dec 2026, worker) - FAIL - m3_divup_drift.*
- 2,343 ex-dates with a >=10% raise: edge after baseline -0.21/-0.57/-0.83% per 40d, pooled t -2.5. Priced at announcement; nothing left at the ex-date.

## Non-earnings 5% gaps (13 Dec 2026, worker) - FAIL - m3_news_gap.*
- UP held: edge +8.1/+1.6/+1.0% but month-clustered t 2.6/0.65/-1.7; DOWN not recovered: +10.2/+3.1/+3.6%, t 1.65/1.65/-0.39. Means driven by crash clusters (2008, 2020); not robust lately.

## Quarter-end window dressing (13 Dec 2026, worker) - FAIL - m3_window_dressing.*
- Top-30 YTD stocks vs equal weight, last 5 days of quarter: +0.12/-0.02/+0.11% (t <= 0.6), no reversal after; control month-ends similar. Nothing.

## tme cost sensitivity (13 Dec 2026, worker) - m3_tme_cost.*
- dSharpe next to core at 0.03/0.05/0.10/0.20%/side: +0.13/+0.11/+0.07/-0.01 (2006-15), +0.06/+0.05/+0.02/-0.05 (2016-26). Fine on Alpaca (VGLT spread ~1-2 bp); dead above ~0.15%/side (IBKR 1k).

## MAX effect (13 Dec 2026, worker) - FAIL / not testable here - m3_max_effect.*
- Low-minus-high MAX quintile: -1.1/-0.7/-1.3%/month (t -2.0..-2.4), i.e. reversed. Today's large caps that were wild in the past are the survivors that won -> the sample is biased exactly against this effect. No conclusion without a point-in-time universe.
- 13 Dec: live code = backtest check for tme: engine tom_dates(pre 4, post 0) on the real NYSE days 2016-Nov 2026 -> held days equal the backtest window on 100% of days (133 trades, 0 mismatches).
- 13 Dec: pre-2003 check with Vanguard Treasury funds is contaminated (fund ex-dividend = last business day -> adjusted data jumps inside the window); not evidence. Raw-close ETF check shows the TLT/IEF/AGG window effect is not a dividend artifact (m3_tme_1990s.md).

## tme conditional on stocks-vs-bonds MTD (13 Dec 2026, worker) - no effect - m3_tme_conditional.*
- Window sum when stocks beat bonds vs not: TLT 36.5 vs 40.1 / 32.0 vs 28.4 bp, IEF 16.6 vs 23.6 / 21.0 vs 26.7; diff t -0.6..+0.15. Unconditional flow (index extension), not pension rebalancing. Keep unconditional.

## Jobs-report day premium (13 Dec 2026, worker) - FAIL - m3_jobs_day.*
- First-Friday return vs other days: SPY t 0.4/0.2, QQQ -0.35/-0.47, TLT -1.9/-0.3, IEF -1.7/-0.8. No announcement premium to trade.

## NEXT (written 12 Dec 2026 20:52 Berlin, worker; supersedes 20:47)
- Paper: MRD + PEAD (tilt) + peadw (strong only) + ROT + tme (VGLT 0.5, last 3 trading days, catch-up). Workflows still off (Needs Felix).
- tme first trade Mon 28 Dec 15:50, exit Thu 31 Dec. Tests: test_tme.py, test_monthend_smoke.py. Evidence files m3_tlt_monthend*, m3_bond_monthend_wide, m3_tme_*.
- Today's FAILs (do not redo): PEAD beat streak, commodity roll window, FX month-end, bond mid-month, bond month-start, FOMC bonds (weak), split drift, dividend-raise drift, non-earnings gaps, window dressing, MAX effect (biased sample), jobs day.
- Open ideas: Treasury auction cycle (needs auction dates; fiscaldata API not reachable from the shell), tme weight 1.0 (do NOT tune without a new reason), point-in-time universe for cross-sectional stock tests.

## Treasury auction cycle (13 Dec 2026, worker) - PASS as diversifier - m3_auction_cycle.*, m3_auction_sleeve.*, m3_auction_robust.*
- Dates: fiscaldata.treasury.gov auctions_query (reachable from the shell with curl -g), all 30y bonds incl. reopenings, 341 since 1979 (auction_dates_30y.csv). TreasuryDirect TA_WS 'auctioned' only serves 250 records.
- TLT return days -4..0 into the auction close vs other days: -7.7/-6.8/-5.7 bp vs +4.4/+4.8/+2.4 (2006-12/13-19/20-26), diff t -1.9/-2.8/-1.4. Post-auction +1..+3 not consistent.
- Short TLT 0.5 on those days (cost 0.03%/side, borrow 0.5%/yr) next to core + tme: Sharpe +0.05/+0.17/+0.06; alone 0.42/0.61/0.35. Placebo -9..-5: -0.11/-0.11/+0.02. Windows -5..0 ... -2..0 all >= 0 in every period.
- Literature: Lou, Yan, Zhang (2013, RFS) supply effect. Engine needs future dates: TreasuryDirect TA_WS 'announced' / 'upcoming' (30y announced Thu, auction next Thu = exactly day -5 -> entry possible at 15:50 on the announcement day).

## Pre-auction short LIVE ON PAPER as sleeve 'auct' (12 Dec 2026 20:26 Berlin, worker) - m3_auction_sptl.*
- ETF check: window -4..0 vs other days, diff t 2008-12/13-19/20-26: TLT -2.3/-3.1/-1.1, SPTL -2.0/-3.2/-1.1, VGLT -2.0/-3.2/-1.1, EDV -2.8/-3.2/-1.3; SPTL corr 0.993 with TLT.
- Engine: kind auct, SHORT SPTL (SCHQ fallback; TLT=ROT, VGLT=tme) 50%, enter 15:50 on trading day -5, cover 15:50 on the auction day; catch-up inside the window; one trade per auction (ledger auct_last); overlapping windows (Feb bond 11th + 30y TIPS 18th) roll instead of cover+re-short; Alpaca asset shortable+ETB check. max_open 10 -> 11, last in config.
- Dates: research/brute/auctions_30y.json from Treasury's tentative schedule PDF (tools/auction_dates.py; needs pdftotext). Now through 13 Apr 2027; engine logs a WARNING when < 3 weeks of dates are left -> re-run the tool monthly.
- Next trades: short 6 Jan 2027 -> cover 13 Jan; 4 Feb -> roll 11 Feb -> 18 Feb; 4 Mar -> 11 Mar; 6 Apr -> 13 Apr.
- tests/test_auct.py (31 checks) + 5 new checks in test_monthend_smoke.py (real config, 6 Jan / 13 Jan); test_pead_wide bar_syms counts updated. test_kill_stale.py hangs locally also before this change (old claude_bot, network) - not caused here.

## Pre-auction window for other terms (12 Dec 2026 20:27 Berlin, worker) - no extension - m3_auction_terms.*
- 10y: TLT -6.9/-3.9/-8.4 bp in window (t -2.5/-2.2/-1.5) BUT outside the 30y week it is gone (t -1.8/-0.4/+0.2) -> it is the same 30y supply week.
- 20y (2020-26 only, own week): TLT -4.7 bp t -1.1, IEF t -1.5. 5y/7y: no effect after 2012. Sleeve stays 30y-only.

## Whole engine with auct (12 Dec 2026 20:35 Berlin, worker) - m4_engine_auct.*
- Sharpe before -> now: 1.14->1.17 (2005-12), 1.56->1.67 (13-19), 1.50->1.54 (20-26); DD -22.5/-20.4->-19.5/-25.8->-23.9. auct alone Sharpe 0.41/0.61/0.35, +1.3..2%/yr of the account, 14 of 21 years positive, corr with engine 0.02, 2022 +3.9%.
- Monthly yardstick (2005-26): p10 -3.2%, median +2.4%, p90 +8.5%, 72% up. ~62 short days/yr (~13 trades).
- PEAD price cache rebuilt at /tmp/claude-0/pead_oc.pkl (347 tickers).

## TIPS pre-auction window (12 Dec 2026 20:41 Berlin, worker) - WEAK, not added - m3_auction_tips.*
- 249 TIPS auctions since 2003, days -4..0 vs days outside TIPS/30y windows: TIP diff t -4.1/-1.45/-1.47 (2004-12/13-19/20-26), SCHP -1.2/-1.4/-1.6, LTPZ -1.2/-1.3/-1.4. Sign always negative, but t < 2 since 2013 and TIP-minus-IEF flips positive (0.9/1.8) -> no real-yield-specific supply effect left; just general duration weakness. ~0.5%/yr at best. Not added.

## auct vs the 1.9x gross cap (12 Dec 2026 20:42 Berlin, worker) - check, no change
- Core (MRD+ROT) gross on auct entry days 2005-26: mean 0.75, median 0.50, p90 1.50. With 0.5 auct: cap 1.9 binds in ~21% of entries (core alone), ~33% if PEAD is full (0.5). auct is last in config -> it is the one shrunk (partial size); if room is 0 the entry is skipped and the catch-up retries on the next window days (auct_last only set after a fill). Expect live auct P&L ~20-30% below the full-size backtest. No change: MRD/PEAD have higher value per unit of gross.

## S&P 500 additions (12 Dec 2026 20:45 Berlin, worker) - NOT TRADABLE here - m3_sp500_add.*
- Wikipedia current members + 'Date added' (survivors only), 266 adds 2005-26. Excess vs SPY days -3..-1: +1.65% (t 3.5) / +0.26% (0.7) / +1.69% (2.8); post +0..19: -2.5% / -0.1% / -0.9%.
- Day profile: gains spread over days -5..-2 = the announcement jump lands at different days -> the -3..-1 number has look-ahead. Needs real announcement times (S&P press releases, no feed here); 2013-19 nothing; d-1 negative lately. Wikipedia has no Nasdaq-100 / S&P change tables any more. Path closed unless an announcement source appears.
- 12 Dec 20:45: engine also merges TreasuryDirect 'upcoming' 30y dates at runtime (tools/auction_dates.upcoming_30y; reachable, ~1-2 weeks ahead); a date moved by <= 5 days replaces the tentative one; network error -> file dates only. 4 more checks in test_auct.py.

## Earnings announcement premium (12 Dec 2026 20:46 Berlin, worker) - FAIL (faded) - m3_earn_premium.*
- 28.9k events, 346 large caps, excess vs SPY minus same-stock baseline. Days -5..-1: +0.28% (t 3.9) / -0.06% (-0.4) / +0.10% (1.2); through the reaction day -5..0: +0.65% (6.0) / +0.28% (3.1) / +0.10% (0.4). Cost 0.10% eats the rest since 2013. Dead.

## auct unseen pre-2006 check with VUSTX (12 Dec 2026 20:47 Berlin, worker) - same sign, weak - m3_auction_1980s.*
- Window -4..0 minus other days (month-end/start days dropped for fund dividends): 1987-95 -7.2 bp/day (t -1.5, 30 auctions), 1996-2005 -1.2 bp (t -0.2, 20 auctions; 30y paused 2001-06), 2006-15 -7.4 (t -1.8), 2016-26 -7.4 (t -1.9). Sign holds in all 4 periods; few events before 2006. Keep auct; no size change.

## German Bund pre-auction window (12 Dec 2026 20:48 Berlin, worker) - FAIL - m3_bund_auction.*
- Finanzagentur auction history since 1999 (bund_auctions_1999.csv; reachable from the shell: emissionshistorie_en.xlsx). ETFs DBXG.DE / EXHE.DE (Xetra, stale quotes dropped).
- Long (15-30Y) Bund auction windows -4..0: diff t -0.9/+0.3 (DBXG), +0.2/-0.4 (EXHE); 10Y: -0.3/-1.0. Since 2016 long Bunds are tapped so often that ~40% of days are 'window'. No German supply effect -> no EUR version for IBKR.
- Side note: the US 30y window shows in Bunds 2016-26 (DBXG t -1.6, EXHE -2.1) = global duration spillover; supports the US sleeve.

## Halloween switch (12 Dec 2026 20:52 Berlin, worker) - FAIL - m3_halloween.*
- Stocks Nov-Apr / long Treasuries May-Oct, 0.14%/order. SPY version Sharpe 1.01 / 0.67 / 0.31 vs B&H 0.65 / 0.44 / 0.82 (1993-05 / 06-15 / 16-26); QQQ 0.39/0.69/0.34 vs 0.11/0.62/0.85. Worked until 2015, broke since 2016 (bonds lost in summers, stocks did fine). Not for IBKR.

## IG/aggregate month-end add-on to tme (12 Dec 2026 20:53 Berlin, worker) - not added - m3_tme_lqd.*
- Same last-3-days window, next to core+tme+auct: LQD 0.25/0.5 dSharpe +0.02/+0.03 (2006-15), +0.01/+0.02 (2016-26); AGG +0.02/+0.05, +0.01/+0.02; DD slightly worse 2016-26. Below the +0.05-in-both rule. AGG window alone Sharpe 1.10/0.76 (low vol) but adds little next to VGLT.

## Treasury long-end buyback days (12 Dec 2026 20:56 Berlin, worker) - WEAK, watch - m3_buyback.*
- fiscaldata buybacks_operations (reachable; treasury_buybacks.csv), 77 long-end (10-30Y) operations since 2024. TLT on the operation day +11.1 bp vs -0.6 (t 1.34, 53% up); IEF +3.1 (t 0.4); days before ~0. Too few events; re-check mid-2027 (~+50 ops). Not added.

## TGA 'liquidity' timing (12 Dec 2026 20:58 Berlin, worker) - FAIL - m3_tga.*
- Daily Treasury Statement cash balance (fiscaldata, tga_daily.csv 2005-26). Long QQQ/SPY next day only if TGA fell over the last 5 published days: on-minus-off t 0.9/0.6 (QQQ 2009-17/2018-26), 0.25/1.0 (SPY); Sharpe below buy & hold in all 4 cells; terciles not monotonic. The popular liquidity story does not time stocks day to day.

## NEXT (written 12 Dec 2026 20:51 Berlin, worker; supersedes earlier NEXT blocks)
- Paper: MRD + PEAD (tilt) + peadw + ROT + tme (VGLT, from 28 Dec) + auct (SPTL short, from 6 Jan). Workflows still off (Needs Felix).
- auct: dates file research/brute/auctions_30y.json runs to 13 Apr 2027 -> re-run tools/auction_dates.py from ~Feb 2027 (Treasury posts the next quarter); engine also merges TreasuryDirect 'upcoming'.
- Today's FAILs (do not redo): 5/7/10/20y + TIPS auction windows, Bund auctions, S&P additions (no announcement data), earnings announcement premium, Halloween switch, LQD/AGG month-end add-on, TGA liquidity timing. WATCH: Treasury buyback days (re-check mid-2027).
- Reachable data sources found today: fiscaldata API (auctions, buybacks, DTS), TreasuryDirect TA_WS, home.treasury.gov PDFs, Finanzagentur xlsx, Wikipedia. Blocked: spglobal.

## Credit-spread regime switch (12 Dec 2026 20:52 Berlin, worker) - FAIL - m3_credit_regime.*
- FRED BAA10Y (reachable; full daily history since 1986). Stocks when spread <= 126d mean else long Treasuries. Monthly SPY: Sharpe 0.78 / 0.97 / 0.50 vs B&H 0.65 / 0.44 / 0.82 (1993-05 / 06-15 / 16-26); QQQ 0.38/0.87/0.56 vs 0.11/0.62/0.85. Great until 2015, worse than B&H since 2016 (2022 bonds). Same story as Halloween: bond hedges broke in 2016-26.

## VIX term-structure filter (12 Dec 2026 20:53 Berlin, worker) - FAIL - m3_vix_ts.*
- FRED VIXCLS/VXVCLS. Hold QQQ only when VIX < VIX3M: Sharpe 0.85 / 0.73 vs B&H 0.59 / 0.85 (2008-15 / 2016-26), DD 2016-26 worse (-40.9 vs -35.1; whipsaw 12 switches/yr). SPY 0.53/0.84 vs 0.39/0.82. No robust gain.

## Long-Treasury big-move continuation (12 Dec 2026 20:54 Berlin, worker) - FAIL - m3_tlt_bigmove.*
- After |TLT move| > 1.5 sd: next 1d/3d signed return VUSTX 1987-94 +9.8 bp (t 3.3; fund NAV staleness, not tradable), 1995-02 ~0; TLT 2003-26 slightly negative (t -0.9..-1.3). No convexity-hedging momentum; mild reversal not significant.
- 12 Dec 20:55: live code = backtest check for auct (m3_auct_livecheck.*): engine auct_window + roll logic on real trading days 2009-Nov 2026, 254 auctions -> held days 1262 = backtest 1262, 0 mismatches (incl. overlapping Feb bond+TIPS windows).

## M7: auction short with real money via CME Micro 30-Year Yield futures (12 Dec 2026 20:56 Berlin, worker) - CANDIDATE - m7_auct_micro_yield.*
- Long 1 Micro 30Y yield future (10 USD/bp; long yield = short bonds) from the close of day -5 to the auction-day close. FRED DGS30, 264 windows 2006-26: yield +2.7 bp per window (t 4.1); per period +3.9/+2.7/+1.9 bp (t 2.5/3.1/1.7).
- 1 contract after ~3.7 USD costs: +23 USD per window, sd 107, worst window -224; per year +292 USD avg (+320/+341/+215), worst year -266, 15 of 21 years up, yearly Sharpe 0.81.
- On ~1,000 EUR that is ~+25%/yr expected but ~-25% in a bad year and -20% in one window: only with Felix's OK, after the paper sleeve (from 6 Jan) shows it live. Needs: futures permission at IBKR, Micro yield futures KID/availability for EU retail, margin (few hundred USD), exact contract month/expiry -> check in IBKR before anything.
- Unlike ETFs, futures are not blocked by the PRIIPs ETF rule, fees are tiny vs the move (3.7 USD vs ~27 USD edge) -> first real-money route found where cost does not kill a small account.

## M7: tme via Micro 30Y yield futures + combined with auct (12 Dec 2026 20:56 Berlin, worker) - CANDIDATE - m7_tme_micro_yield.*
- 30y yield over the last 3 trading days of the month (FRED DGS30, no fund-dividend issue): -1.7/-3.3 bp (t -1.9/-3.0) in UNSEEN 1987-94/1995-01, -3.1/-2.1/-1.0 (t -2.6/-3.4/-1.2) in 2006-12/13-19/20-26. Strong confirmation of tme before ETFs existed.
- 1 contract: +324/+213/+80 USD/yr (2006-12/13-19/20-26), worst month -324.
- auct + tme, 1 contract each: +499 USD/yr avg, sd 494, worst year -289, 18 of 21 years up, yearly Sharpe 1.01. 2026 YTD -289 (both sleeves had a bad 2026).
- Same caveats as auct-futures: Felix's IBKR futures permission/KID/margin, paper proof first (tme from 28 Dec, auct from 6 Jan).

## auct on 30y yields 1979-2001 (12 Dec 2026 21:00 Berlin, worker) - pre-2006 weak - m3_auction_yield_1979.*
- Yield change into the auction (day -5 -> 0) vs other 5-day changes: 1979-89 +3.0 vs -0.3 bp (t 0.7, 38 windows, noisy era), 1990-01 -0.2 vs -0.3 (t 0.1, 39), 2006-15 +3.0 vs -1.0 (t 3.8), 2016-26 +2.5 vs 0.0 (t 2.9).
- Honest read: the auction effect is a 2006+ phenomenon (monthly 30y auctions, bigger supply); pre-2006 quarterly auctions show little. tme, by contrast, holds back to 1987. For M7 sizing: trust tme more than auct.
- 12 Dec 21:02: which tenor (m7_yield_tenor.md, 2006-26): auct window 10y/20y/30y +1.6/+2.1/+2.7 bp (t 2.3/3.2/4.1) -> 30Y contract; tme last 3 days -2.4/-1.9/-2.1 bp (t -4.4/-3.7/-4.0) -> Micro 10Y contract (bigger move, more liquid). yield_ticket.py + shadow use DGS10 for tme.

## tme on 10y yields since 1962 (12 Dec 2026 21:03 Berlin, worker) - MECHANISM CONFIRMED - m3_tme_yield_1962.*
- Last-3-days yield change minus other 3-day changes: 1962-75 t -0.1, 1976-85 +0.2 (nothing before bond indexing), then 1986-95 -2.3 bp (t -2.3), 1996-05 -2.0 (t -2.0), 2006-15 -2.5 (t -2.7), 2016-26 -2.7 (t -4.0). The effect switches on exactly when bond index benchmarks took over (Lehman Agg 1986) and holds 40 years -> index-extension mechanism, not data mining. Strongest evidence we have for any sleeve.

## tme size/instrument revisit (12 Dec 2026 21:04 Berlin, worker) - keep VGLT 0.5 - m4_tme_edv.*
- Next to core + auct, Sharpe 2007-15 / 2016-26: none 1.07/1.54, VGLT 0.5 (live) 1.21/1.60, EDV 0.5 1.21/1.61 (DD worse -19.5/-23.6), VGLT 1.0 1.30/1.64 (DD -19.4/-24.4). 1.0 adds +0.09/+0.04 -> fails +0.05-in-both and costs ~2.6 pp DD; core gross > 1.4 in 17% of window days (cap would shrink it). No change.
- 12 Dec 21:05: PEAD readiness check: tools/pead.load_releases on all 346 names live -> 15 releases in the last 10 days, 0 fetch errors (yfinance source still works). COST beat +14.5% on 10 Dec but gapped only +0.3% on 11 Dec -> no trade missed.
- 12 Dec 21:06: last 10 days' PEAD signals by the live rule (gap >= 5%, held, beat): DOCU 4 Dec (+14.3%), SNPS 9 Dec (+7.4%) - both before PEAD was in the live config (11 Dec), so nothing was missed by the workflow switch-off. Useful for the PEAD shadow cross-check.
- 12 Dec 21:08: CME yield futures specs (cmegroup.com article 'micro treasury futures vs yield futures'): 10 USD/bp fixed DV01, tick 0.1 bp = 1 USD, cash-settled, 2 monthly contracts, last trade = last business day of month (BrokerTec 15:00 ET fix). -> tme exit day = expiry of the front month: trade the NEXT month for tme. Tickets updated.
- 12 Dec 21:08: auct fallback SCHQ check (2019-26): corr 0.997 with SPTL, vol 15.0 vs 15.1%, window -6.2 vs -5.9 bp/day (other days +0.9/+0.8). Equivalent fallback.
- 12 Dec 21:08: 30y pre-auction window in equities/gold (m3_auction_equities.md): QQQ/SPY/XLU/GLD not weaker in the window (t -0.6..+1.2, mostly positive) -> the effect is bond-specific supply, auct adds no equity risk on top of MRD.
- 12 Dec 21:09: tme window length on 10y yields (m3_tme_window_yield.md): last 1/2/3/4/5/6 days t -4.2/-3.4/-2.9/-2.0/-2.2/-1.5 (1986-2005) and -3.7/-4.4/-4.4/-4.1/-4.3/-3.5 (2006-26). Most of the move is in the last 1-2 days; 3 days (live) is fine in both eras. No change.
- 12 Dec 21:09: access check: CME publishes PRIIPs KIDs for Treasury yield futures (EN/DE etc. on cmegroup.com 'PRIIPs Futures Products') -> not blocked for EU retail like US ETFs. IBKR FAQ 'How can I trade CME Micro Treasury Yield futures (2YY, 5YY, 10Y, 30Y)': needs 'United States Futures' trading permission; live data needs a CME top-of-book or futures bundle subscription. Felix's step (only if he decides later): enable US futures permission in IBKR settings.
- 12 Dec 21:09: tme alone on 1 10-Year Yield future, 41 years (m7_tme_10y_years.md): +266/+203/+266/+231 USD/yr per decade-block (1986-95/96-05/06-15/16-26), 31 of 41 years up, worst year -614, worst month -324, yearly Sharpe 0.63. Smallest, steadiest real-money candidate: ~+20%/yr on 1k EUR with ~-50% worst-year risk at 1 contract -> too big for 1k; fine from ~3-5k.

## NEXT addendum (21:09 Berlin, worker)
- M7 real-money candidate = bond-calendar trades on CME yield futures (tme on 10Y, auct on 30Y). Tools: tools/yield_ticket.py (tickets, DST-safe), scorecard 'yield-futures shadow' (FRED DGS10/DGS30 from 14 Dec). Evidence: m7_auct_micro_yield, m7_tme_micro_yield, m7_tme_10y_years, m3_tme_yield_1962, m3_auction_yield_1979, m7_yield_tenor. Risk: 1 contract ~ -300..-600 USD in a bad year -> sensible from ~3-5k, or 1k only if Felix accepts it. Never before paper/shadow proof (decide ~Mar 2027 with M4).
- Open checks: auct live paper trades (6-13 Jan, 4-18 Feb); FRED shadow numbers each month.
- 12 Dec 21:11: tme along the curve (m3_tme_curve.md): last-3-day yield change 2y/5y/10y/30y = -2.9/-2.9/-2.3/-2.6 bp (t -3.9/-3.6/-2.9/-3.5) in 1986-2005 and -2.5/-3.1/-2.4/-2.1 (t -5.2/-5.5/-4.4/-4.1) in 2006-26 -> month-end demand across the whole curve. Per contract (m7_tme_curve_contract.md) 5YY best 2006-26 (+327 USD/yr, Sharpe 1.12, worst year -54) and OK 1986-2005 (+308, 0.59). Ticket tool + shadow switched tme leg to 5YY (same 'biggest bp move' rule as before).
- 12 Dec 21:14: M7 combo auct(30Y) + tme(5YY), 1 contract each, 2006-26 (m7_combo_5y30y.md): +621 USD/yr avg, sd 536, yearly Sharpe 1.16, worst year -236 (2023), 20 of 21 years up, 2026 +31. (Contract choice made after looking -> expect somewhat less.)
- 12 Dec 21:14: pre-auction yield change for 2y/5y/7y/10y auctions on their own yields (m3_auction_yields_terms.md): 2y t 4.0/1.7/-1.7, 5y 3.0/1.0/-0.2 (2003-12/13-19/20-26) -> faded; 7y negative; 10y 0.5/2.6/1.9 (same week as 30y). No new futures leg; only 30Y auct.
- 12 Dec 21:15: tme quarter-end vs other month-ends on 5y yields: -2.5 vs -3.2 bp (1986-2005, diff t 0.45), -3.3 vs -3.0 (2006-26, t -0.29). Same every month -> flat sizing stays.
- 12 Dec 21:15: pre-holiday day in 10y yields (outside month-end windows): -1.3 bp (t -2.3) in 1986-2005 but +0.9 bp (t +2.1) in 2006-26 -> sign flipped, FAIL.
- 12 Dec 21:16: full local CI suite (all tests except the old claude_bot kill_stale) PASS; scorecard expectation line for yield futures added.

## M7 daily path risk of the yield-futures plan (12 Dec 2026 21:30 Berlin, worker) - SIZE WARNING - m7_path_risk.*
- auct(30Y long yield) + tme(5YY short yield), 1 contract each, daily mark-to-market 2006-26, fixed size on 1,150 USD: +625 USD/yr, but max account DD -830 USD (-72%, bottom Nov 2023), worst rolling 12 months -736 (-64%), worst trade mark-to-market -574 (auct), worst day -314 (6 Mar 2020). Legs never overlap (max 1 contract open... 2 in theory, 0% of days both).
- Bootstrap 1 year (resampled months): median +611, p5 -149, P(loss > 25%) 2.5%, P(loss > 50%) 0.5%.
- 2020-26 weaker: +462/yr, daily Sharpe 0.75, DD -830.
- Read: calendar-year numbers (worst year -236) hide the path; a 1k EUR account would have been down ~70% at the 2023 low. Rule for M7: 1 contract only from ~3,500 USD (DD <= ~25%), or tme-only 5YY (smaller) - see next check.
- 12 Dec 21:36 per-leg path risk (m7_path_legs.md, 1 contract, 2006-26): tme 5YY +330 USD/yr, max DD -658 (needs ~2,600 USD for DD<=25%), Sharpe 0.98 = safest leg; auct 30Y +310, DD -721 (~2,900); tme 2YY DD -887, tme 10Y DD -1,029, auct 10Y weak. Combo (both) DD -830 -> ~3,300 USD. No single leg fits 1k EUR at DD<=25%. M7 order of entry if Felix ever grows to ~3k: tme 5YY first.
- 12 Dec 21:41 stops / vol skip on yield legs (m7_path_stops.md): daily-close stops at -60/-100/-150 USD and a high-vol skip all LOWER Sharpe in both halves (tme 5YY 1.03/0.93 -> 0.80-0.96/0.68-0.88; auct 30Y 0.69/0.66 -> 0.38-0.59) and do NOT cut max DD (-658 -> -717..-817). FAIL: no stops; size is the only risk control (and the same holds for the paper tme/auct ETF sleeves).

## Post-auction rebound, 30y (12 Dec 2026 21:46 Berlin, worker) - FAIL - m3_post_auction.*
- 30y yield after the auction close vs other days: falls 2006-12 / 2013-19 (k=2: -2.5 / -1.0 bp, t -2.6 / -1.8) but NOT 2020-26 (+0.6, t +0.3) nor 1979-2001 (t -0.1). TLT long +1..+3 days: +16-19 bp/day 2006-12 (t 2.2), +4 2013-19 (t 0.7-1.0), -5..-7 2020-26 (t -0.6..-1.1). Faded and flipped -> no long-after-auction leg. Path closed.

## Month-end bond effect outside the US (12 Dec 2026 21:52 Berlin, worker) - MECHANISM IS GLOBAL - m3_tme_global.*
- Last 3 trading days vs other days (local govt-bond ETFs, 2005-15 / 2016-26, diff t): Canada XGB 2.2 / 4.0, German DBXG 3.0 / 2.0, German long EXHE 3.1 / 1.9, UK long gilts GLTL 2.2 / 1.6, UK gilts IGLT 0.5 / 1.6, Euro long IBGL 0.7 / 0.5, Euro all SEGA 0.4 / 0.8, US TLT 2.9 / 2.5; JGB 2510.T -0.4 (BoJ yield control). 15 of 16 non-JGB cells positive.
- Read: index extension at month-end moves bonds in every market with index-tracking money -> tme is a real, broad effect (strongest support yet). EUR version (DBXG, ~+8 bp/day in the window 2016-26 = ~23 bp/month gross) still dies on IBKR fees at 1k EUR (~25 bp round trip); ~+1%/yr from ~5k EUR. No engine change.
- 12 Dec 21:57 US-listed intl bond ETFs in the month-end window (m3_tme_intl_us.md): window effect present (BNDX t 0.4/2.3, IGOV 1.8/1.3, BWX 1.0/1.4) but as a 25% add-on to VGLT tme Sharpe 1.07/0.43 -> BNDX 1.03/0.43, IGOV 0.93/0.33, BWX 0.92/0.35 (FX noise, small moves after costs). Not added.
- 12 Dec 22:03 PEAD release-time check (pead_release_hours.md): 346 names, ~8.3k timestamps, 0 errors, 0 date-only stamps; 99.6% clearly BMO (2-11h) or AMC (16-23h); 36 midday -> next session (same as research). reaction_day logic safe.
- 12 Dec 22:10 MBS / TIPS month-end (m3_tme_mbs_tips.md, m3_tme_tip_mbb.md): strong window effect in both halves (MBB t 2.2/3.6, TIP 2.4/3.5, SCHP 2.3/3.5, VMBS 0.4/3.7) = index extension in MBS/TIPS indexes too (more mechanism support). But as an add-on next to core+tme+auct: TIP 0.5 +0.04/+0.04 Sharpe, MBB +0.01/+0.03, SCHP +0.01/+0.03 -> below the +0.05-in-both rule. Not added (TIP 0.5 closest; recheck if VGLT window weakens).

## CFTC positioning (TFF) as a timing signal (12 Dec 2026 22:18 Berlin, worker) - FAIL - m3_cot.*, cot_fetch.py, cot_tff.csv
- NEW data source reachable: publicreporting.cftc.gov Socrata API (dataset gpe5-46if, TFF futures-only, weekly 2006-26). cftc.gov zip files are blocked (403).
- Leveraged-fund and asset-manager net/OI z-scores (156w) vs forward 1w/4w returns of SPY/QQQ/IEF/TLT from the Friday release: no cell with |t| >= 2 (38 cells). Most consistent: TY leveraged funds contrarian for IEF (t -1.5 / -1.7, 1w) = basis-trade noise, too weak. No timing value.
- 12 Dec 22:24 auct live-feed check: TreasuryDirect 'upcoming' JSON fetched live (13 securities, up to 23 Dec): fields securityTermYear + competitiveAuctionCloseDate exist as the parser expects (e.g. 20y reopening '19-Year 11-Month', year 19 -> correctly ignored). No 30y in the list yet (Jan 13 auction is announced ~early Jan) -> engine uses the file (next window 6-13 Jan). OK, no change.
- 12 Dec 22:30 auct by auction type/size (m3_auction_size.md, fiscaldata offering amounts -> auctions_30y_sizes.csv): new issue vs reopening and big vs small offering FLIP between 2006-15 and 2016-26 (big +5.4 vs +2.1 bp, then +1.5 vs +3.5) -> no sizing rule. 30y TIPS windows: +2.5 bp (t 1.2) then +0.1 (t 0.1, 25 windows) vs nominal +2.8/+3.0 (t 2.4/3.1). Watch: if TIPS windows stay flat, drop them from auctions_30y.json (~3 of 13 trades/yr). No change now (not consistent in both periods).
- 12 Dec 22:38 COT commodities (m3_cot_commod.md, legacy dataset 6dca-aqww): spec/commercial net z for gold/silver/crude/copper vs GLD/SLV/USO/CPER, 32 cells, max |t| 1.4, signs flip between periods -> FAIL. COT closed as a timing source.
- 12 Dec 22:35 Nasdaq-100 annual reconstitution adds (idea: buy adds between the Dec announcement and the 3rd-Friday effective date): BLOCKED - no add history on Wikipedia (Nasdaq-100 page, list page), globenewswire 403, nasdaq.com unreachable. Needs a manual list; not worth Felix's time.
- 12 Dec 22:43 bond day-of-week (m3_bond_dow.md, DGS10/DGS30 1986-2026, tme+auct windows removed): Monday yields rise in 3 of 4 decades (30y t 2.2/0.3/-1.0/3.1) but reversed 2006-15; other weekdays |t| < 1.9 and flip -> FAIL, no weekday tilt for bond sleeves.
- 12 Dec 22:52 smaller contract for M7? CME Micro Treasury futures (cmegroup.com 'understanding micro treasury futures', 2024): only Micro Ultra 10-Year (MTN, 10k face, DV01 ~8.7 USD/bp, tick 1.56 USD) and Micro Ultra Bond (MWN, DV01 ~22 USD/bp), cash-settled, quarterly. No micro 2y/5y. MTN = ~87% of the 10Y yield future's risk -> tme on MTN max DD ~ -900 USD (from m7_path_legs 10Y row) -> no smaller route for 1k EUR. Smallest sensible: tme on 5YY (10 USD/bp) from ~2,600 USD.
- 12 Dec 22:58 scorecard EXPECT for yield futures now carries the path-risk sizing (~3,300 USD for both legs, ~2,600 for 5YY month-end). All CI tests pass locally except test_kill_stale (old claude_bot, local-env only; passes in CI).
- 12 Dec 23:03 weak vs strong 30y auctions by bid-to-cover (m3_auction_btc.md): post-auction 1-5 day yield moves do not differ (diff t 0.1-1.3, both periods) -> no conditional post-auction trade. Pre-auction rise was bigger before weak auctions in 2006-15 (t 2.3) but not 2016-26 (0.4). FAIL.

## tme by yield trend (12 Dec 2026 23:15 Berlin, worker) - real pattern, no tradable gain - m3_tme_regime*.*, m4_tme_trend_tilt.*
- Month-end yield drop vs same-regime baseline: after 63d of FALLING yields -5.4 / -4.7 bp (5y, t -4.7/-4.8; 1986-05 / 2006-26), after RISING yields -1.1 / -2.9 (t -0.9/-3.5); 10y same shape. Baseline drift ~0, so not plain momentum. Explains the weak 2026 (rising yields).
- Engine test (TLT 63d return at entry -> weight 0.75 / 0.25, same average): sleeve Sharpe 0.84 -> 0.64 (2006-15), 0.62 -> 0.67 (2016-26); engine Sharpe 1.21 -> 1.19 / 1.60 -> 1.62. Fails the +0.05-in-both rule -> keep flat 0.5. Use the pattern only to set expectations: in rising-yield months expect a small tme edge.
- 12 Dec 23:20 M7 tme on 1 5YY only after 63d of falling 5y yields (m7_tme_regime_futures.md): half the trades, Sharpe 0.96/0.90 vs every-month 0.80/0.97 (1986-05 / 2006-26), +265/+227 vs +310/+328 USD/yr, max DD -703/-547 vs -914/-658 -> account for DD<=25% ~2,200-2,800 USD (vs 2,600-3,700). Smaller risk, not small enough for 1k EUR. Option for M7 if Felix reaches ~2.5k.
- 12 Dec 23:25 auct by 63d yield trend (m3_auct_regime.md): excess yield rise in the window after falling yields +4.0/+5.2 bp (t 2.1/3.4), after rising +3.2/+1.2 (t 1.8/0.8) (2006-15 / 2016-26). Same direction as tme (both bond-calendar trades work best after bond rallies) but the 2006-15 gap is small -> no filter. Note: both sleeves may underperform while yields keep rising (as in 2026).
- 12 Dec 23:33 scorecard: new 'bond regime' line (bf_scorecard.bond_regime, ^FVX 63d change) sets the expectation for tme/auct (falling yields -> strongest; rising -> weak). Now: 5y -6 bp over 63 days (falling). 3 new test checks in test_bf_scorecard.py, all pass.
- 12 Dec 23:45 corporate tax days (15 Apr/Jun/Sep/Dec, m3_taxday.md): days -2..+2 for SPY/QQQ/TLT/IEF, 40 cells: no day with the same sign and |t| >= 2 in both 2003-14 and 2015-26 (SPY +1: t 2.6 then -0.5). FAIL.

## NEXT (written 12 Dec 2026 23:48 Berlin, worker; adds to the 21:09 block)
- M7 sizing is now path-based (m7_path_risk, m7_path_legs, m7_tme_regime_futures): 1k EUR is too small for any yield-futures leg; entry point tme on 5YY from ~2,600 USD (or ~2,200 with the falling-yield filter). No stops (m7_path_stops FAIL). No smaller CME contract.
- Today's FAILs (do not redo): post-auction rebound, auction size/type/bid-to-cover splits, CFTC TFF + legacy COT timing, bond weekday, tax days, tme trend tilt in the engine, intl/MBS/TIPS month-end add-ons (real effect, below the +0.05 rule). Blocked: Nasdaq-100 reconstitution history.
- New data source: publicreporting.cftc.gov (Socrata). fiscaldata auctions_query has offering_amt + bid_to_cover (auctions_30y_sizes.csv).
- Watch: 30y TIPS auction windows (flat since 2016) -> mid-2027; scorecard 'bond regime' line for tme/auct expectations.
- 12 Dec 23:53 tme placebo (m3_tme_placebo.md, 1986-2026, 490 months): last-3-days t -6.45 (5y) / -5.25 (10y); the next best of 16 other fixed 3-day positions is only t -1.10 / -1.19. The month-end window is a 5+ sigma outlier, not a lucky pick among many windows.
- 12 Dec 23:59 tme instrument by tenor at similar risk (m4_tme_tenor_etf.md): engine Sharpe TLT 0.5 (live) 1.21/1.60, IEF 1.0 1.20/1.64, IEI 1.5 1.20/1.63, mix 1.20/1.62 (2006-15 / 2016-26). Intermediate better only since 2016 (sleeve Sharpe 0.91-0.96 vs 0.62) -> fails +0.05-in-both; keep VGLT 0.5. Revisit if VGLT window stays weak in 2027.

## Buyback blackout calendar (12 Dec 2026 22:37 Berlin, worker) - FAIL - m3_buyback_window.*
- Open window (quarter day 15-45) vs blackout (last 10 + first 14 days) on SPY/QQQ/RSP, 1995-2010 / 2011-26: no cell |t| > 1.6; 2011-26 blackout even slightly better (SPY +6.8 vs +4.8 bp, t 0.6). Open-window-only SPY Sharpe 0.48 vs b&h 0.82. Closed.

## Insider purchases, SEC Form 4 (12 Dec 2026 22:41 Berlin, worker) - FAIL on large caps - m3_insider.*, insider_fetch.py
- NEW data source: SEC 'Insider Transactions Data Sets' (sec.gov/files/structureddata/data/insider-transactions-data-sets/<YYYYqN>_form345.zip, User-Agent header needed), 2006q1-2026q1 (2026q2+ not posted yet). 833k purchase lines (code P). Rebuild with insider_fetch.py (~1 min; file 16 MB, not committed).
- Large caps (346 PEAD + 79 unseen): 60d excess vs SPY 2006-15 +3.4% (t 4.9), clusters +6.4%, CEO/CFO +6.8% -> 2016-26 +0.85% (t 1.3), clusters t -0.4, CEO/CFO t 1.1. 20d: t 1.95 / 0.73. Faded -> FAIL. Next: small/mid caps (where the literature finds it), with survivorship caveat.

## CPI / jobs days with exact release dates (12 Dec 2026 22:44 Berlin, worker) - FAIL - m3_macro_days.*, macro_release_dates.*
- NEW data: exact US CPI and jobs-report release dates 2000-2026 from ALFRED vintages (alfredgraph.csv returns max 12 vintage columns per call, named by requested date). macro_release_dates.csv kept for later tests.
- CPI day, day before CPI, jobs day, day before jobs on SPY/QQQ/TLT/IEF, 2001-13 vs 2014-26: 0 cells with same sign and |t| >= 2. Pre-CPI day flipped (QQQ t -2.0 -> +1.8). QQQ CPI day +15/+18 bp (t 0.95/0.95) consistent but weak. Closed.

## VIX expiry cycle (12 Dec 2026 22:51 Berlin, worker) - FAIL - m3_vix_expiry.*
- VIXY/SVXY by trading days to VIX expiry (Wed 30 days before next month's 3rd Friday), 2012-18 / 2019-26: no bucket |t| >= 2; SVXY last-5-days-before-expiry t 0.93/0.71 only. Closed.
- 12 Dec 22:50 full CI suite locally (37 test files from tests.yml, with alpaca-py installed): all pass.

## FOMC cycle even/odd weeks (12 Dec 2026 22:52 Berlin, worker) - FAIL - m3_fomc_cycle.*
- Cieslak-Morse-Vissing-Jorgensen: 2005-16 even-week premium real (SPY +8.8 vs -2.3 bp/day, t 2.5; QQQ t 2.9); 2017-26 reversed (SPY +3.0 vs +9.1, t -1.3). Gone after publication. Closed.
- 12 Dec 22:53 PEAD x prior insider buying (pead_insider.md, wide events, SEC data): with buys >= 50k in prior 120d 40d excess +1.0/+1.1% vs +1.5/+0.2% without (diff t -0.33 / +0.52) -> no PEAD filter.
- 12 Dec 22:54 aggregate insider buying (count z-score vs 24m) as SPY/IWM timing (m3_insider_aggregate.md): 3-month t -3.8 (2008-15, insiders bought too early into 2008) vs +0.7 (2016-26) -> sign flips, FAIL.
- 12 Dec 22:55 flight-to-quality reversal (m3_flight_reversal.md): after SPY <= -2%/-1.5% days TLT/IEF fall next 1-3 days in all 16 cells, but 2015-26 |t| <= 1.4 -> FAIL; QQQ bounce = MRD's edge already.
- 12 Dec 23:03 insider-buy clusters on ALL US names (m3_insider_small.md, 13.5k events, 4.9k names, excess vs IWM): 2016-26 60d +0.2% (t 0.0), >= 3 insiders t 1.05 - and this is biased UP (delisted names missing). FAIL. Insider path closed (large, small, aggregate, PEAD filter).

## IBKR option D order-ticket tool (12 Dec 2026 23:05 Berlin, worker) - BUILT - tools/optd_ticket.py, tests/test_optd_ticket.py
- Prints the real-money ticket for option D in the UCITS twins (LYMS, SXRC priced via IS04.DE, 4GLD, XEON): whole shares, 10-pt band per leg, XEON absorbs, fee reserve 4 x 1.40 EUR, limit = close +/- 0.3%. Places nothing. --held/--cash for an existing portfolio, --preview = today's signal.
- Preview on 11 Dec close (m7_optd_ticket_preview.md): Nasdaq part only ~18% (QQQ 21d vol 41% -> vol scaling 15/41), rotation in cash (126d mom TLT -2.4%, GLD -11.8%, both < 0) -> 1 LYMS + 5 XEON, 2 orders ~2.80 EUR. Not advice; Felix decides after M4.
- Test added to tests.yml (13 checks pass).
- 12 Dec 23:07 month-end window in bond-proxy equities (m3_monthend_proxies.md): VNQ/IYR/PFF positive both periods (t 1.2-1.8), uncorrelated with the TLT window; XLU/XLP nothing. VNQ+PFF basket t 0.87/1.84, sleeve Sharpe 0.41/0.55 -> FAIL (below rule). Watch only.
- 12 Dec 23:10 scorecard now prints the option D ticket preview each night (fresh 1,000 EUR, today's signal), via optd_ticket.report(); scorecard + ticket tests pass, full scorecard run OK.
- 12 Dec 23:11 EIA report days (m3_eia_day.md): USO/XLE Wednesday flips -> nothing. UNG Thursday (gas storage) is the weekday outlier in both periods (-34/-27 bp, t -1.8/-1.7); short-UNG-Thursday after costs t 1.95/1.44, Sharpe 0.64/0.46 -> below rule, WATCH only.
- 12 Dec 23:12 UNG Thursday on NG futures 2000-26 (m3_ung_thursday.md): the weakest weekday moves with the storage report (Wed in 2000-01 under AGA, Thu from 2002 under EIA: t -1.28 unseen 2002-06, -1.6, -1.23). Mechanism hint, still below rule (no period t 2, Sharpe ~0.5-0.6). WATCH mid-2027.

## Watch-list shadow (12 Dec 2026 23:12 Berlin, worker) - BUILT - tools/watch_shadow.py, tests/test_watch_shadow.py
- Frozen near-miss rules tracked forward from 14 Dec in the nightly scorecard (EOD, no orders): ung_thu (short UNG Wed->Thu close), reit_me (VNQ+PFF last 3 days), tip_me (TIP last 3 days). Gives a clean out-of-sample record to decide mid-2027.
- Back-check Jun-Dec 2026 (in-sample of nothing, just a sanity look): ung_thu -6 bp/trade (27), reit_me -53 bp (6), tip_me -17 bp (6) -> all three weak lately; another reason not to add them now.
- 12 Dec 23:14 MSCI quarterly review days (m3_msci_rebal.md): EEM/VWO day after rebalance +55-59 bp (t 2.7-2.8) in 2016-26 but negative in 2005-15; day 0 flips too -> FAIL.
- 12 Dec 23:15 CPI/jobs days on GLD/UUP/SLV/IWM (m3_macro_days2.md): 0 of 16 hold in both 2007-16 and 2017-26 (UUP CPI day t -2.2 only recently) -> FAIL. Macro-day path closed.

## NEXT (written 12 Dec 2026 23:15 Berlin, worker run B; adds to the 23:48/21:09 blocks)
- New tools this run: tools/optd_ticket.py (IBKR option D ticket, also in the nightly scorecard), tools/watch_shadow.py (frozen near-miss rules: ung_thu, reit_me, tip_me; decide mid-2027). Both have tests in tests.yml; CI green.
- New data: SEC insider data sets (insider_fetch.py, 2006q1-2026q1), exact CPI/jobs release dates (macro_release_dates.csv via ALFRED; alfredgraph.csv max 12 vintages per call).
- Closed this run (do not redo): buyback blackout calendar, CPI/jobs days (8 ETFs), VIX expiry cycle, FOMC even weeks, insider buys (large/small/aggregate/PEAD filter), flight-to-quality reversal, bond-proxy month-end, EIA oil day, MSCI review days.
- Watch: UNG on gas-storage day (weak day moved with the report in 2000-01 -> mechanism hint).
- Ops: local main branch of the clone can be stale/diverged; work on a fresh branch from origin/main and push HEAD:main (git reset --hard was blocked by the permission guard).
- Weekday runs: run tools/bf_scorecard.py and commit logs/bf_scorecard.md (shadows start 14 Dec); workflows are still OFF (Needs Felix).
- 12 Dec 23:16 weekday/report-day for CORN/WEAT/SOYB/DBA/USO/GLD/CPER/UNG (m3_ag_weekday.md, 2011-18 / 2019-26): 0 of 40 cells same sign |t| >= 2 both -> FAIL.
- 12 Dec 23:16 MRD dips on CPI/jobs/FOMC days (m3_mrd_newsday.md): next-day bounce smaller in 6/6 cells but |t| <= 1.4, 2016-26 gap 2-6 bp -> no filter, MRD unchanged.
- 12 Dec 23:17 bond yields first 5 days of Jan/quarter/month (m3_bond_january.md, FRED 1986-2026): no new-year rally; month-start yield rise +2 bp (t ~2, 2006-26 only) = known month-start give-back -> FAIL.
- 12 Dec 23:21 FINRA daily short volume (m3_short_volume.md, finra_shvol_fetch.py; cdn.finra.org CNMS files from Aug 2018 reachable): weekly low-minus-high short-volume quintile +15 bp/wk (t 2.3) 2019-22 -> +3 bp (t 0.45) 2023-26, below rebalancing costs; rank IC negative both (t -0.7/-2.7). MRD x short volume flips. FAIL.
- 12 Dec 23:22 Cboe equity put/call (2006-19) and SKEW (1990-2026) timing (m3_pc_skew.md): P/C contrarian only 2013-19 (t ~3), 0 in 2007-12, file stopped 2019; SKEW high -> weaker 20d SPY (t -1.2/-1.8) too weak. FAIL.
- 12 Dec 23:24 Fed net liquidity (WALCL - TGA - RRP, FRED) timing (m3_net_liquidity.md, *2.py, *3.py): naive weekly t 3.1-3.5 both halves, not momentum, driven by WALCL (QE pace). But persistent regime -> year-block bootstrap p 0.06/0.10, ex-big-QE p 0.23; SPY 1.5/0.5 tilt Sharpe 0.76 vs 0.75 (2018-26). FAIL (looks good only with naive t).
- 12 Dec 23:25 tme by Fed balance-sheet regime (m3_tme_qe.md, WALCL 13w change, 2003-26): 5y month-end drop -2.4 / -2.3 / -3.4 bp (t -2.6 / -2.4 / -3.3) for growing / flat / shrinking -> works in QE and QT. Robustness PASS, no change.
- 12 Dec 23:26 auct by Fed balance-sheet regime (m3_auct_qe.md, 2006-26): pre-auction excess 30y yield rise +3.1 / +2.4 / +2.4 bp (t 3.0 / 2.1 / 1.9) for growing / flat / shrinking -> robust, no change.
- 12 Dec 23:26 tme by inflation regime (m3_tme_inflation.md, CPI y/y with 2-month lag, 1986-2026): 5y -2.4 / -2.6 / -3.8 bp (t -3.2 / -3.1 / -4.8) for < 2% / 2-3% / > 3% -> robust in every inflation regime.
- 12 Dec 23:27 FX carry / momentum with CurrencyShares ETFs (m3_fx_carry.md): carry pair Sharpe -0.16/0.22, 3m momentum 0.03/-0.49 (2008-16/2017-26) -> FAIL.
- 12 Dec 23:28 MRD by macro regime (m3_mrd_macro_regime.md, 2000-26): positive in all; Sharpe 0.80 / 1.28 / 0.55 for CPI < 2 / 2-3 / > 3%, 1.36 / 0.64 / 1.13 for Fed BS growing / flat / shrinking. Now: CPI 3.7% (high) + BS flat = both weak regimes -> expect the low end (~0.6), same as unseen 2005-15.
- 12 Dec 23:28 ROT by macro regime (m3_rot_macro_regime.md, 2005-26, full weight): Sharpe 0.15 / 1.09 / 0.58 for CPI < 2 / 2-3 / > 3%; 0.45 / 0.46 / 0.98 for Fed BS growing / flat / shrinking. Today high CPI + flat BS -> modest. ROT is in cash now (TLT -2.4%, GLD -11.8% over 126d).
- 12 Dec 23:29 scorecard: new 'macro regime' line (bf_scorecard.macro_regime, FRED CPIAUCSL + WALCL): shows CPI and Fed balance-sheet regime with the historical MRD/ROT Sharpe in it. Now: CPI 3.7% high, BS flat -> MRD 0.55/0.64, ROT 0.58/0.46. 3 new test checks pass.
- 12 Dec 23:30 auct by inflation regime (m3_auct_inflation.md, 2006-26): excess pre-auction 30y rise +3.2 / +2.6 / +2.0 bp (t 3.2 / 2.5 / 1.4) for CPI < 2 / 2-3 / > 3%. Today high CPI -> expect weaker auct (like 2026). No change.
- 12 Dec 23:30 PEAD by macro regime (pead_macro_regime.md, live-rule events 2004-26): 40d excess +1.0 / +2.1 / +1.1% (CPI < 2 / 2-3 / > 3%, t 1.5/2.6/0.6), +1.5 / +1.8 / +0.7% (BS growing/flat/shrinking). Today mixed -> ~+1..1.5% per trade.
- 12 Dec 23:31 engine core by macro regime (m4_engine_regime.md): all 2006-26 Sharpe 1.42; CPI > 3% 1.08; BS flat 0.95; BOTH (today) 0.28 (+5.9%/yr, month median +0.5%, p10 -3.7%; 9 short episodes, 2026 -7.0% in-regime). M4: a weak early-2027 start is expected in this regime; judge vs this line. Per sleeve in this regime: MRD Sharpe ~0.0 (vs 1.08 overall), ROT 0.33, tme 0.37, auct 0.43 -> MRD is the weak part; no switch-off (would be fit on ~9 episodes).
- 12 Dec 23:33 regime sensitivity (m4_regime_sensitivity.md): MRD weaker inside 'CPI > c and |BS 13w| <= b' for all 9 pairs (in 0.85..-0.96 vs out ~1.2); tightest bucket (today: BS +0.04%) Sharpe -0.6..-1.0 on 200-310 days. Direction robust, size not. Expectation only; possible future research: a pre-registered regime gate tested on non-US data (e.g. EWJ/EWG MRD + local CPI) before any use.
- 12 Dec 23:33 gold into COMEX first notice day (m3_gold_fnd.md): FND window vs same window other months t -0.59 / -0.05 -> FAIL.
- 12 Dec 23:34 pre-registered cross-asset check (m4_regime_other_etfs.md): dip-buy rule on 12 non-MRD ETFs, 11 of 12 weaker inside 'CPI > 3% + |BS 13w| <= 1%' (median Sharpe 0.09 vs 0.67). Broad effect, but same 514 days -> not time-OOS. No engine gate now; forward test + nightly regime line collect evidence. Real-money MRD (if ever) only outside this regime.
- 12 Dec 23:35 time-OOS regime check on ^GSPC 1966-2005 with monetary base as balance-sheet proxy (m4_regime_history.md): dip-buy itself fails pre-2000 (1966-85 Sharpe ~-2, autocorrelated index), 1986-2005 in 0.01 vs out -0.11 -> no time-OOS support. Regime reading = 2006-26 expectation only, never a gate.
- 12 Dec 23:35 NY Fed primary-dealer Treasury positions (m3_dealer_positions.md; NEW source markets.newyorkfed.org API, weekly 2013+): level / 4w change vs next 1-4w TLT/IEF: signs flip between 2013-19 and 2020-26 -> FAIL.
- 12 Dec 23:37 tme vs repo funding (SOFR-EFFR at day -4, m3_tme_funding.md, 2018-26): yield drop in all terciles (5y -1.9 / -4.0 / -2.1 bp), not monotonic -> no filter.

## 13 Dec 2026 run (worker, from 01:18 Berlin)
- 13 Dec 01:25 same-calendar-month seasonality (Keloharju) on 30 ETFs (m3_seasonality.md): top3/top5 by same-month history UNDER equal weight in both halves (excess -3.0/-2.0 %/yr, t -1.2/-0.8), long-short 5-5 t -0.6/-0.6 -> FAIL. Closed.
- 13 Dec 01:27 Russell June reconstitution (m3_russell_recon.md, IWM-SPY, 2001-13 / 2014-26, 13 events each): small caps beat into recon (-5..-1: +0.6/+0.5%, t 1.8/1.35) and lag after (+1..+5: -0.6/-0.8%, t -1.1/-1.9). Same sign both halves but t < 2 and only 1 event/yr (~+1%/yr on one sleeve) -> FAIL as a sleeve; note only.
- 13 Dec 01:30 nightly scorecard run (weekend): OK, MRD live-vs-EOD 3/3 match, option D preview 1 LYMS + 5 XEON, shadows start 14 Dec. Workflows still all disabled_manually except tests (API check).
- 13 Dec 01:35 PEAD feed check for Mon 14 Dec (pead.load_releases on all 346 live names): 8 recent/next releases found (ADBE, AVGO, AZO, COST, CPB, LULU, SNPS with surprise; ORCL 14 Dec 16:00 surprise None -> reaction day 15 Dec). Reaction-day bars: only SNPS (9 Dec, gap +7.4% held, surprise +7%) was a signal = before PEAD went live; COST/AVGO/ADBE/LULU/AZO/CPB no signal. Nothing missed, feed works.
- 13 Dec 01:40 lead-lag between ETFs (m3_leadlag.md, 8 pairs fixed in advance, 2004-14 / 2015-26): leader coefficients mostly NEGATIVE (reversal, not lag), SPY->HYG flips (+5.8 -> -7.5 t); spread trade Sharpe -1.3..0.9, no pair positive in both halves above 0.5 -> FAIL.
- 13 Dec 01:45 PEAD on S&P 400 mid caps (pead_midcap.md, 394 names, 28.7k events, current members = bias UP): live rule 40d excess +1.7/+1.2/-0.04% (2004-12/13-19/20-26, t 2.3/1.9/-0.1); quarter-clustered edge vs all events t 0.6/1.4/0.9 (all 1.66). Weaker than large caps, dead since 2020 -> do NOT widen peadw to mid caps.
- 13 Dec 01:47 mid-cap strong events (pead_midcap_strong.md, as peadw: gap>=10 or surprise>=10): 40d +2.5/+1.2/-0.2% (t 2.6/1.7/-0.4), clustered t 0.7/1.4/0.1 -> strong filter does not rescue mid caps. Closed.
- 13 Dec 01:50 mid-month payday window in SPY/QQQ/IWM (m3_midmonth_eq.md, 1994-2009 / 2010-26): days -1/0/+1 around the 15th mostly above average (SPY +13 vs +5 bp 2010-26) but t 0.7-1.1 since 2010 (only SPY k=+1 t 2.4 in 1994-2009) -> FAIL, too weak for a sleeve.
- 13 Dec 02:00 S&P 400 index changes 2012-26 (m3_index_moves.md, Wikipedia changes table, 477 market-cap events with prices, excess vs SPY): adds, promotions to the 500 and demotions show no post-effective drift (0..+20d / 0..+60d |t| <= 1.1 in 2019-26; 2012-18 tiny n). Pre-effective signs flip. FAIL. NEW data: Wikipedia S&P 400 changes table (date/add/remove/reason, 2012-26) readable via curl+read_html.
- 13 Dec 02:08 PEAD x 52-week high (pead_52wh.md, live/wide/mid event sets, 40d excess): NEAR-high events NOT better (large caps diff t -1.5..+0.6); in mid caps FAR events beat NEAR (t -2.2 / -0.9 / -2.2; far +3.3/+1.7/+1.5%) but large caps do not agree -> no filter (a far-only mid-cap rule would be a post-hoc rescue). FAIL.
- 13 Dec 02:14 day after a US market holiday (m3_postholiday.md, 1995-2010 / 2011-26): SPY/QQQ/IWM/TLT nothing (|t| <= 1.4, signs flip). GLD +51 / +18 bp vs +7 / +2 (t 2.3 / 1.7, n 55 / 149) - gold trades abroad during US holidays, so part is 2 days of return in one; as a sleeve (~10 trades/yr) Sharpe ~0.3 -> FAIL, watch only.
- 13 Dec 02:20 ex-dividend day in 12 ETFs (m3_exdiv.md, total return, 2005-15 / 2016-26): no ETF positive with |t| >= 2 in both halves (XLU +18/+27 bp t 1.1/1.4, VNQ t 0.5/1.0; monthly bond ETFs ~0). SPY/IWM ex-days 2016-26 negative (t -2.6/-1.9) = these fall on quarterly triple-witching Fridays (opex, tested). FAIL.
- 13 Dec 02:30 time-series factor momentum (m3_factor_mom.md; NEW source: Ken French data library mba.tuck.dartmouth.edu zip files reachable, daily to Oct 2026): 12m>0 rule on SMB/HML/RMW/CMA/MOM does not beat always-on (diff t -1.2 / -0.3 / +0.8 for 1975-04 / 05-15 / 16-26); Sharpe 0.33/0.24 since 2005. ETF version (MTUM/QUAL/USMV/VLUE/IJR vs SPY) negative 2014-19 and 2020-26. FAIL.
- 13 Dec 02:40 scorecard: new 'auct date list' line (bf_scorecard.auct_horizon): warns when research/brute/auctions_30y.json has < 45 days of future 30y auction dates (TreasuryDirect 'upcoming' lists a 30y auction only ~1 week ahead = too late for the day -5 entry). Now: last 2027-04-13, 121 days, OK. 3 new test checks pass, scorecard run OK.
- 13 Dec 02:47 month-end window in HYG/JNK/EMB/MUB/BKLN (m3_tme_hy.md, 2008-16 / 2017-26): all positive in both halves (+2..13 bp/day vs ~1) but t >= 2 only in 2008-16 for EMB/BKLN; 2017-26 t 0.5-1.6 -> below the rule, no add-on. VGLT (live) t 2.25 / 2.66. Also re-ran tools/auction_dates.py: PDF still ends 2027-04-13 (7 dates), file current.
- 13 Dec 03:00 M7 MRD via IBKR US-ETF CFDs (m7_mrd_cfd.md). IBKR.ie: EEA retail can't buy US ETFs (no KID) 'but they can be traded as CFDs'; US share CFD USD 0.005/sh, min USD 1/order; financing assumed Fed funds + 1.5%. MRD QQQ-only, 1x: 1,150 USD Sharpe 0.15/0.68 (06-15/16-26, fee 0.10%/side) = worse than QQQ b&h (0.62/0.85); 3,000 USD 0.53/1.06, DD -17%; 5,750 USD 0.65/1.18. 2x leverage at 1,150: 0.46/0.99 but DD -33%. 3 slots need ~5.7k. Read: CFD route lowers the real-money MRD threshold to ~3k USD (QQQ leg only, 1x), below the 5k stock basket. Not for 1k EUR. Felix to-check later: QQQ CFD listed + financing rate in his account.
- 13 Dec 03:10 M7 tme+auct via IBKR TLT CFDs (m7_bond_cfd.md; fee min 1 USD, financing FF+1.5% long / FF-1.5% short): at 1,150 USD 1x both legs Sharpe 0.42/0.38 (06-15/16-26), +3.3%/yr, DD -14%; 2x 0.64/0.62, +10%/yr, DD -25%; 3,000 USD 1x 0.69/0.67. As overlay on option D (m7_optd_bondcfd.md, 1,000 EUR): optD 0.97/0.85 (+10.1/+9.3%/yr, DD -15/-18) -> +1x overlay 1.00/0.94 (+13.8/+12.9%/yr, DD -23) -> +2x 1.04/1.00 (+21%/yr, DD -32/-25). 1x adds ~+3.6%/yr but Sharpe gain +0.03 in 06-15 (< +0.05 rule); needs a margin account and a TLT CFD. FIRST route for the bond-calendar edge at 1k EUR (futures needed ~2.6k+). Next: paper proof = the auct/tme sleeves on Alpaca + FRED shadow; Felix to check TLT CFD in IBKR.
- 13 Dec 03:18 TLT-CFD bond-calendar cost sensitivity (m7_bond_cfd_sens.md, 1,150 USD 1x): fin spread 1.5->3% costs ~0.5%/yr, half-spread 1->3 bp ~1%/yr, but min fee 1->2 USD turns it NEGATIVE (Sharpe -0.01/-0.08). Base years up 13 of 21, range -6..+24%. Read: at 1k EUR the route lives or dies on the USD 1 minimum; fragile -> not a go-live candidate before ~3k USD (fee/notional <= 0.035%).
- 13 Dec 03:25 M7 CFD ENGINE (m7_cfd_engine.md): MRD on QQQ CFD (1x on signal) + tme long / auct short on TLT CFD (1x), min fee USD 1, financing FF+/-1.5%. 3,000 USD: Sharpe 0.81 / 1.24 (2006-15 unseen for MRD, t ~2.6 / 2016-26 fit), CAGR 12.7 / 22.0%, max DD -17.5 / -16.2%, 19 of 21 years up (worst 2015 -1.8%, 2006 -1.0%); 5,750 USD 0.95/1.38; 1,150 USD 0.35/0.77 (fees). QQQ b&h 0.62/0.85, DD -53/-35. PASSES the unseen rule from ~3k USD -> best real-money route found so far once Felix has ~3k USD. Before money: (1) Felix checks QQQ + TLT CFDs and the financing rate in IBKR, (2) paper proof = the same sleeves already live on Alpaca paper (MRD, tme, auct) + 3 months forward.
- 13 Dec 03:35 CFD engine adversarial check (m7_cfd_engine_check.md): with +5 bp MRD / +2 bp bond slippage (15:50 entry vs close; m1_exec_1550 saw -12.7 bp on signal days, later +5 bp) 3,000 USD Sharpe 0.81 -> 0.46 (t 1.45) 2006-15, 1.24 -> 0.88 2016-26; +10/+5 bp -> 0.08/0.50. Bootstrap 2006-15 (with slippage): median 0.46, P(<0) 2.4%. ~150 orders/yr, MRD ~51 round trips needing a 21:50-Berlin order. VERDICT DOWNGRADE: passes only with close-price fills (MOC-type order on the CFD, to verify) -> 'candidate', not 'pass'. Option D stays the 1k plan.
- 13 Dec 03:42 web check: IBKR Market-on-Close order lists products 'Stocks, ETFs, CFDs, Warrants' (interactivebrokers.ie/en/trading/orders/moc.php) -> CFD engine can get close-price fills: decide at ~15:45 NY (94% signal agreement with the close, m1_exec_1550), send MOC. Then the base case (Sharpe 0.81/1.24 at 3k USD) is the right yardstick minus small signal-mismatch cost. Status: candidate from ~3k USD; MOC + CFD availability to confirm in Felix's account.
- 13 Dec 03:55 ENGINE: optional market-on-close orders (bf_live.moc_ok, strategy p.moc true; default OFF -> live config unchanged, no 'moc' key in live_tomorrow.json). With p.moc and at <= 15:45: MRD entries and exits as Alpaca 'cls' orders (fill = official close = what every backtest assumes); after 15:49 NY falls back to DAY market. sync_closed keeps pending MOC entries; safety flatten skips queued MOC exits. tests/test_moc.py (7 checks) added to tests.yml; full suite passes. Pushed Sat 19:5x NY (outside the 15:00-16:05 window). To switch on later (after ~4 weeks of slippage data in the scorecard): set p.moc true and p.at 15:45 for mrd. Caveat: Alpaca cls cutoff assumed ~15:50 NY.
- 13 Dec 04:00 Alpaca docs (orders-at-alpaca): 'CLS orders submitted after 3:50pm but before 7:00pm ET will be rejected'; after 7pm queued for the next day's auction; whole-share only (no fractional); table marks CLS 'Yes*' (contact sales) -> paper support unverified. Engine guard 15:49 matches. Before switching p.moc on: one manual paper test order (or a dry day with at 15:45 and a log check of the order status).
- 13 Dec 04:10 tools/cfd_shadow.py: EOD forward shadow of the CFD engine (3,000 USD; MRD-QQQ + tme/auct on TLT; USD 1 fee, FF+/-1.5% financing from FRED; rules frozen 13 Dec), in the nightly scorecard from 14 Dec. Sanity back-run 2026 YTD: +11.4% (+343 USD), DD -12.2%, QQQ +4.6%; legs mrd +16.7%, tme -5.0%, auct +0.5% (matches m7_cfd_engine 2026 +12.6%). tests/test_cfd_shadow.py (7 checks) in tests.yml; scorecard run OK.
- 13 Dec 04:20 CFD engine by account size (m7_cfd_threshold.md, MOC fills): unseen 2006-15 Sharpe 0.35 (1,150 USD) / 0.52 (1,500) / 0.67 (2,000) / 0.76 (2,500) / 0.81 (3,000) / 0.89 (4,000) / 0.96 (6,000); beats QQQ b&h unseen Sharpe 0.62 from ~2,000 USD, passes 0.8 from ~3,000. With +5 bp slippage (no MOC) never passes below 6k (0.60). Also: engine calendar check for tme (entry 28 Dec, exit 31 Dec; Jan entry 26 Jan) and auct (entry 6 Jan for 13 Jan, catch-up 7 Jan, Feb 11 rolls into the Feb 18 TIPS window) as designed.
- 13 Dec 04:28 sentiment data: AAII sentiment.xls 403 (blocked), NAAIM exposure page has no parsable table -> sentiment path not testable from here (and literature says weak). Alpaca Europe = broker-API (B2B) only per news (WealthKernel, Xetra), no new retail answer -> path stays as noted 12 Dec.
- 13 Dec 04:33 deeper-dip MRD on a QQQ CFD for small accounts (m7_cfd_deepdip.md, 3x3 grid fixed in advance): IBS<0.1 halves trades (50 -> 25-31/yr) and lifts 1,150 USD unseen Sharpe 0.15 -> 0.28-0.36, but 2016-26 drops 0.68 -> 0.47-0.54 and every cell stays below QQQ b&h (0.62/0.85). FAIL - no MRD variant works at 1k EUR; option D stays.

## NEXT (written 13 Dec 2026 ~02:05 Berlin, worker run C; adds to the 12 Dec blocks)
- NEW M7 route: IBKR US-ETF CFDs (EEA retail can't buy US ETFs, can trade them as CFDs; USD 0.005/sh, min USD 1; MOC orders allowed on CFDs). 'CFD engine' = MRD-QQQ + tme/auct on TLT: passes from ~3k USD with close fills (m7_cfd_engine*.md, m7_cfd_threshold.md); forward shadow tools/cfd_shadow.py in the scorecard from 14 Dec. At 1k EUR nothing beats option D (m7_cfd_deepdip, m7_bond_cfd_sens).
- ENGINE: optional MOC orders for MRD built (p.moc, default OFF; tests/test_moc.py). Switch-on rule: after ~4 weeks of fill-vs-close data, if MRD entry slippage > ~5 bp -> set mrd p.moc true + p.at 15:45 (Alpaca cls cutoff 15:50 ET), and watch one day of logs.
- Scorecard: 'auct date list' horizon line (warns < 45 days; file ends 2027-04-13, Treasury PDF has nothing newer yet -> re-run tools/auction_dates.py from ~Jan 2027).
- Closed 13 Dec (do not redo): calendar-month seasonality, Russell recon, ETF lead-lag, mid-month payday, S&P 400 index changes, ex-dividend days, post-holiday (GLD watch only), PEAD mid caps (+strong split), PEAD x 52w high, factor momentum (Ken French data reachable), HY/EM/muni month-end, deep-dip MRD for small accounts.
- New data: Wikipedia S&P 400 changes table (curl + read_html), Ken French daily factors (mba.tuck.dartmouth.edu zips), mid-cap PEAD events (pead_events_mid.csv). Blocked: AAII (403), NAAIM (no table).
- Workflows still disabled_manually (engine OFF) -> Needs Felix item stands.
- 13 Dec 04:40 turn-of-month (last + first 3 days) on EFA/EEM/EWJ/EWG/IWM/GLD/SLV/USO/DBC/VNQ/XLE/XLF (m3_tom_wide.md, 2004-14 / 2015-26): 0 of 12 with t >= 2 in both; best EEM t 1.4/1.6, GLD only recently (-0.3 -> 1.9). FAIL - TOM closed for all asset classes.
- 13 Dec 04:45 CFD engine alpha vs QQQ (appended to m7_cfd_engine_check.md, 3,000 USD, MOC): beta 0.41-0.42; alpha +7.7%/yr t 1.79 (2006-15 unseen), +13.4% t 3.05 (2016-26), +14.3% t 2.33 (2020-26). Unseen alpha just under t 2 -> 'candidate', consistent with the earlier verdict.
- 13 Dec 05:10 ENGINE START FIX (no Claude task needed): bf_live scheduled runs fired 8-14 h late (12 Dec: 10:42/10:45 UTC = 05:4x NY) and the 14:52-NY Claude idea push (Market watch task) is disabled -> even with the workflow enabled the engine would not have run. Now: (1) a SCHEDULED run may start any time on a NY weekday before 15:55 (weekends stop at the guard); (2) early jobs hand over so the deciding job starts fresh between 14:30 and 15:00 NY (11:00 on half days); hand-over chain = existing workflow_dispatch step; (3) engine reads today's session from the Alpaca calendar: holiday -> exits at once ('closed'); half day before the open -> shift 180 (MRD 12:50). tests/test_session_start.py (4 checks) in tests.yml; full suite passes. Public repo -> Actions minutes free. Also removed logs/bf_live/2026-12-12.log (test junk committed earlier this run by my save script; scorecard unaffected).
- 13 Dec 05:15 bf_live.yml: + Sunday crons (19/20/21 UTC :07/:37). Late crons start the NEXT NY day's chain; Friday's land on Saturday (guard stops them), so Monday needed its own source. On-time Sunday firings are stopped by the weekday guard.
- 13 Dec 05:25 ratio mean reversion (20d z > 2, 10d max) on GLD/SLV, GLD/GDX, XLE/USO, EWA/EWC, XLK/SMH, IEF/TLT (m3_ratio_mr.md, 2007-16 / 2017-26): no pair positive in both halves above Sharpe 0.6; GLD/SLV and XLE/USO lose. FAIL - pairs path closed.
- 13 Dec 05:30 CFD engine leave-one-leg-out (m7_cfd_engine_check.md g): all 3 legs 0.81/1.24; MRD+tme 0.78/1.15; MRD+auct 0.60/1.16; tme+auct 0.69/0.67. Each leg adds in both halves (auct +0.03/+0.09, tme +0.21/+0.08) -> keep all three; no single leg carries it.
- 13 Dec 05:40 scorecard: new 'engine runs' line (bf_scorecard.run_coverage): weekdays since start (NYSE 2026-27 holidays listed) without a ledger day -> 'MISSED n: dates'. Makes a dead engine (workflow off / late start) visible at once. Now: 1 of 1. 2 test checks added.
- NEXT addendum 13 Dec 02:20 Berlin: ENGINE START no longer depends on Claude tasks: late GitHub crons (they fire the next NY morning) start a wait+hand-over chain on NY weekdays (final job 14:30-15:00 NY; 11:00 on half days), Sunday crons cover Monday, holidays exit via the Alpaca calendar (tests/test_session_start.py). After Felix enables 'BF live engine (paper)': check logs/bf_live/<date>.log for 'early start ... hand over' lines and the scorecard 'engine runs' line. If GitHub drops crons entirely, the only fallback left is workflow_dispatch by hand. Scheduled tasks seen (read-only, 13 Dec): Market watch (14:52 push), Regime check, Radar refresh = all disabled; worker enabled.
- 13 Dec 05:50 simulated the bf_live.yml guard step in bash with faked dates (21 cases): schedule runs go Mon-Fri 00:30/09:00/14:45, stop 15:58 and Saturday; half day 24 Dec go 12:00, stop 12:58; push events keep the old 14:40-15:55 window; workflow_dispatch always goes (hand-over chain). All as intended.
- 13 Dec 06:00 IBKR share-CFD financing (interactivebrokers.co.uk ibkr-share-cfds): BM +/- 1.5% below tier I PLUS 1% for MiFID retail -> +/- 2.5%. CFD engine with retail financing (m7_cfd_engine_check.md h): 2,000 USD 0.63/1.05, 3,000 USD 0.77/1.20, 6,000 USD 0.92/1.34 -> pass threshold moves to ~3.5-4k USD. tools/cfd_shadow.py switched to FIN 0.025 before its first day (14 Dec); test updated (7/7 pass).
- 13 Dec 06:05 doc section 6: 'pause Regime check' obsolete (already disabled); new check item: Market watch / Regime check / Radar refresh all disabled since 12 Dec 09:29-10:23 UTC -> Felix to confirm. Full suite + CI green (7fae5e2).
- 13 Dec 06:12 CFD engine MRD-QQQ leg in the dot-com crash (m7_cfd_engine_check.md i; 3,000 USD, retail financing, MOC): 2000-02 Sharpe 0.47, +10.7%/yr, max DD -30.5% vs QQQ -35.8%/yr, DD -83%; years 2000 +36.9, 2001 +18.1, 2002 -16.3; 2003-05 Sharpe 1.09. Survives the crash but a -30% drawdown is possible -> size the real account so -30% is bearable.
- 13 Dec 06:15 MOC switch yardstick (from m1_exec_1545.md): a 15:45 decision agrees with the close signal on 91% of symbol-days (94% at 15:50); with MOC the fill is the close, so the only cost is the ~9% mismatch days instead of ~5-13 bp on every trade. Prefer MOC (p.moc + at 15:45) if live 15:50 fills show > ~5 bp slippage after ~4 weeks.
- 13 Dec 06:20 CFD engine go-live yardstick (m7_cfd_yardstick.md; 4,000 USD, retail financing, MOC): 2006-15 Sharpe 0.84 (t 2.67), +13.3%/yr, DD -17.4%, alpha +8.2%/yr t 1.9; 2016-26 1.27, +22.6%/yr, DD -16.1%; months p10 -2.7% / median +1.3% / p90 +5.6%, 65% up; 19 of 21 years up (2006 -0.5, 2015 -1.3); 2008 +24.8% vs QQQ -41.7%. Passes Sharpe rule at 4k; alpha t just under 2 -> needs the forward shadow.

## 13 Dec 2026 run D (worker, 03:17-04:05 Berlin; NOTE: the 'HH:MM' stamps on the lines below were guessed and run ~1-4 h ahead - real times are in git log. Always take stamps from `TZ=Europe/Berlin date`; earlier runs' stamps may be off the same way.)
- 13 Dec 03:30 Treasury quarterly refunding announcement day (m3_refunding_day.md; dates = TreasuryDirect announcementDate of the refunding 10y, 88 events 2005-26; NEW: TreasuryDirect TA_WS securities/search JSON reachable): day +1 yields fall in both halves (30y -1.7 / -0.9 bp, t -1.7 / -1.1; TLT +21 / +17 bp t 1.2 / 1.1); day 0 flips sign (TLT -18 -> +17 bp). Below the t >= 2 rule -> FAIL, watch only (overlaps month start).
- 13 Dec 03:40 earnings repeat (pead_repeat.md): prior-quarter surprise top quintile vs next report's gap: live 107 names top-minus-all t -0.6 / -0.7 (bottom quintile gaps MORE), unseen wide +0.14 / +0.12 pp t 1.2 / 0.9, mid caps t 0.9 / 1.9 (clustered <= 1.7). No 'hold over the next report' edge -> FAIL.
- 13 Dec 03:55 LIVE-CODE REPLAY (m4_replay.py/.md): ran tools/bf_live.py itself (DRY, stubbed broker; one daily bar, price = close) over 990 trading days 2023-26 for mrd, rot, tme, auct and compared holdings after each day with a plain close-based reference of the same rules: 100% agreement in all 4 sleeves (mrd 966 / rot 853 / tme 144 / auct 268 position-days). First try showed ROT 68% - a replay artifact (2026-adjusted history vs raw price); live mirrors 'adjusted as of today' so no engine bug. Engine code = backtest rules. PEAD not covered (needs release feed).
- 13 Dec 04:10 LIVE PEAD CODE REPLAY (m4_replay_pead.py/.md): bf_live s_pead/pead_exits + pead.signal/weight over 2023-26 with releases stubbed from the event files: engine 88 trades vs research capacity sim 89, 85 identical; 0 engine trades outside the rule (252 qualifying events). The 7 differences are slot timing (40 trading days vs 56 calendar days in the sim) and same-day picks among strong events (alphabetical vs file order). No bug; PEAD code = research rule.
- 13 Dec 04:20 tests/test_replay.py (in tests.yml): network-free regression guard - replays the live bf_live code over 700 synthetic days and checks mrd/rot/tme/auct holdings against a plain rule reference (4 checks, all pass). Mutation check: changing tme pre 4->3 or mrd ibs 0.30->0.32 makes it FAIL -> it catches silent rule drift in future engine edits.
- 13 Dec 04:40 engine P&L from the live-code replay 2023-26 (m4_replay_pnl.md; in-sample yardstick): no cap 48.5%/yr, Sharpe 1.71, DD -23.4%, beta 0.83, alpha +21.8%/yr t 2.4 vs QQQ 25.9%/yr, 1.20. 2026 YTD +12.3% (Sharpe 0.55, DD -23%) vs QQQ +4.8%. Sleeves %/yr: mrd 20.8, pead 10.5, rot 8.9, auct 1.6, tme 0.9. Gross > 1.9x on 157 of 990 days (median 1.2x, max 2.6x).
- 13 Dec 04:45 1.9x gross cap cost (m4_gross_cap.md): live behaviour (held positions keep size, new entries shrunk in config order) costs 48.5 -> 40.9%/yr, Sharpe 1.71 -> 1.57; MRD pays most (20.8 -> 15.4%/yr, trimmed on ~120 days) because PEAD/ROT/auct holdings fill the room before MRD's daily entry. Alternatives (in-sample): rot+tme+auct at 0.35 Sharpe 1.65; MRD reserve 1.0 (others may not use MRD's room) 1.60 / 43.5%/yr; pead 7/3.5% 1.58. Best gain +0.08 Sharpe on fit years only -> NO CHANGE now. Expect live ~15% below uncapped backtests. Next: test 'rot+tme+auct 0.35' on 2006-26 core (no PEAD) before any change.
- 13 Dec 05:00 gross cap 2006-26 (m4_gross_cap_long.md; reference rules incl. PEAD from event files): uncapped Sharpe 1.11 / 1.63 (06-15 / 16-26), live cap 1.9 1.04 / 1.63 (CAGR 24 -> 21%, 43 -> 40%); rot+tme+auct 0.35 1.01/1.60; MRD reserve 1.0 0.93/1.61 (hurts unseen half); reserve 0.67 1.04/1.66; pead 7/3.5% 1.13/1.60. No variant +0.05 in both halves -> KEEP the live cap policy. Cap costs ~0.07 Sharpe / ~3%/yr in 2006-15, ~0 in 2016-26. Closed.
- 13 Dec 05:15 ENGINE: fit_gross now counts this run's own orders (bf_live.closed_syms / pending_gross): exits sent this run (incl. queued MOC exits) free their room at once; entries sent but not yet shown as positions still use room. Before, the Alpaca positions endpoint could lag a second after our orders -> a month-end ROT switch (sell TLT, buy IAU) or MRD exit could shrink the next entry, and back-to-back entries could overshoot the 1.9x cap and get rejected. tests/test_gross_cap.py +4 checks (8/8); full suite passes. Pushed Sat ~21:45 NY (outside 15:00-16:05).
- 13 Dec 05:30 MRD signal breadth (m3_mrd_breadth.md): next-day bounce per signalling ETF 2006-15: 1/2/3 signals +15/+13/+14 bp (flat); 2016-26: +4/+18/+39 bp (broad dips much better recently). Sizing 1/n_signals (idle slots into the signalling ETF): Sharpe 0.72/1.19 vs live 0.67/1.37; max 0.5 per ETF 0.69/1.32. Neither +0.05 in both -> keep 1/3 each. Note: single-ETF signals have been weak since 2016 (t 0.4) -> watch, no gate (2006-15 says equal).
- 13 Dec 05:45 bond-calendar legs via 3x TMF to free gross (m4_tmf_gross.md; same exposure at 1/3 gross, TMF costs not modelled): tme+auct via TMF Sharpe 1.09 / 1.69 vs live 1.07 / 1.62 (06-15 / 16-26); tme only 1.06/1.66; 1.5x exposure 1.15/1.72 (= more risk, not efficiency). Same-exposure gain +0.02 in the unseen half < +0.05, plus unknown TMF borrow fee for the short and embedded financing -> NO CHANGE. Closed.
- 13 Dec 06:00 scorecard: new 'gross cap' line (bf_scorecard.cap_trims): parses bf_live logs for entries shrunk/skipped by the 1.9x cap, per sleeve (trims, skipped, USD cut). Makes the ~3%/yr cap cost (m4_gross_cap*.md) visible in the forward test. 2 test checks added; scorecard run OK ('no entry trimmed so far').
- 13 Dec 06:15 ENGINE: close() retries up to 3x (2 s apart) when Alpaca answers 'insufficient qty' because a just-cancelled order still holds the shares (seen 3x in the 7 Dec log: AMZN/NVDA/SPY exits failed). Other errors: no retry, as before. Each retry uses a new client order id. tests/test_close_retry.py (4 checks) in tests.yml; full suite passes. Also checked: all 346 PEAD names have recent price data (no dead tickers). Logs since 7 Dec: no other errors.
- 13 Dec 06:25 PEAD in the live-code replay, raw vs SPY-hedged (m4_replay_pead_excess.md): +10.5%/yr of the account raw, +4.8%/yr after removing SPY (t 1.8), beta 0.28, avg gross 0.32; hedged positive every year 2023-26 (+2.1 / +6.6 / +4.1 / +6.4%). Current-member names = survivor bias up -> expect less forward. Consistent with research (edge real but modest since 2020).
- 13 Dec 06:45 scorecard: new 'Calendar sleeves' section (bf_scorecard.sleeve_calendar, uses the engine's own tom_dates/auct_window): planned ROT/tme/auct trades in the next 30 trading days. Now: 28 Dec tme buy VGLT, 31 Dec ROT decision + tme sell, 6 Jan auct short SPTL, 13 Jan cover, 26 Jan tme buy. 2 test checks; scorecard run OK.
- 13 Dec 06:55 ROT lookback blend (m3_rot_blend.md): avg of 63/126/252-day returns: ROT alone Sharpe 0.61/0.39 vs live 126d 0.66/0.47; next to MRD 0.95/1.41 vs 0.98/1.45 (06-15 / 16-26). Blend worse in both -> keep 126. Closed.

## NEXT (written 13 Dec 2026 ~07:00 Berlin, worker run D; adds to earlier blocks)
- Engine verified: live code replay = rule reference 100% (m4_replay*.md); tests/test_replay.py guards it in CI. Two fixes pushed: fit_gross counts own orders of the run; close() retries 'insufficient qty'.
- Gross cap 1.9x: costs ~3%/yr in 2006-15, ~0 since 2016; no better policy (reserve/TMF/weights all fail +0.05-in-both). Scorecard shows actual trims ('gross cap' line) -> judge after ~3 months.
- Scorecard new: 'Calendar sleeves' (next 30 trading days), 'gross cap' trims.
- Closed this run: refunding-announcement day (watch only), earnings repeat, MRD breadth sizing, ROT lookback blend, TMF for bond legs.
- New data: TreasuryDirect TA_WS securities/search (announcementDate per security).
- Still Needs Felix: enable 'BF live engine (paper)' workflow (+ 'Trade ledger').
- 13 Dec 07:05 tools/optd_shadow.py back-run 2006-26 (the nightly IBKR option D shadow code itself): Sharpe 0.97 / 0.85, CAGR 10.1 / 9.3%, DD -15.5 / -17.9% (06-15 / 16-26) = exactly the research numbers (m7_optd_bondcfd.md). Shadow code = research rule. Option D stays the 1k EUR plan.
- 13 Dec 07:15 tools/core_shadow.py weights vs the live-code replay holdings 2023-26 (mrd + rot): 989 of 990 days identical; the 1 difference (QQQ 19 Sep 2023, day after an ex-dividend) comes from adjusted vs raw closes in a borderline RSI2/IBS case. Shadow = engine. Also read tme_run: in a running month it counts only days so far, but tme_line shows finished months only -> no visible error.
- 13 Dec 07:25 tools/pead_shadow.trades vs the live-code PEAD replay 2023-26 (same stubbed releases): 88 of 88 entries identical (same day, same stock). The 7 diffs vs the research sim (m4_replay_pead.md) are the sim's 56-calendar-day slots; engine and shadow agree exactly.
- 13 Dec 07:45 tests/test_pead_replay.py (in tests.yml): live PEAD code vs EOD PEAD shadow on 320 synthetic days, 40 names, 2 sleeves -> must pick identical trades. It FOUND a shadow bug: pead_shadow.trades allowed a 2nd overlapping trade in a name already held (engine skips held names) -> fixed (skip same-symbol overlap). Real data: never happens (earnings ~63 trading days apart > 40-day hold), so past shadow numbers unchanged. 3 checks pass; PEAD/scorecard tests pass.
- 13 Dec 07:55 tests/test_replay.py +1 check: tools/core_shadow.weights must equal the engine's mrd+rot holdings on all 440 synthetic days (pass). Engine, core shadow and PEAD shadow are now locked together by CI.
- 13 Dec 08:05 tests/test_replay.py +2 checks: core_shadow.tme_run / auct_run windows = engine tme/auct holdings on synthetic data (finished months). All 7 checks pass.
- 13 Dec 08:15 MRD single-ETF signals by ETF (m3_mrd_single.md): signal alone (other 2 not) next-day bp 2006-15 / 2016-26: QQQ +39 / +7, SMH +24 / +7, XLK -29 (t -2.2, n 73) / -9 (t -0.5, n 45); with others +13..15 / +28..46. 'Skip XLK when alone' = negative both halves but t < 2 in 2016-26 and post-hoc on small n -> no rule; watch.
- 13 Dec 08:20 unseen 2001-05 check of 'XLK alone' (m3_mrd_single.md, now 3 periods): XLK alone +83 bp (t +3.0, n 47) = opposite sign. Noise on small n -> idea closed, no rule.
- 13 Dec (run D, ~04:12 Berlin) tools/cfd_shadow.py FIX: the tme leg counted the last 3 bars of a RUNNING month as the month-end window, so the nightly CFD shadow booked ~3 days of false tme P&L mid-month (self-corrected only after month end). Now the trading days left in the running month (NYSE 2026-27 holidays) are added. +1 test check (8/8).
- 13 Dec (run D, ~04:20 Berlin) PEAD x abnormal reaction-day volume (pead_volume.md; volume / 20-day mean, terciles, x40): attention theory says low volume -> more drift; data: low minus high t -2.2 / +0.7 (live, 06-15 / 16-26), -0.6 / -0.7 (wide); clustered |t| <= 0.8. If anything high volume drifts more in 3 of 4 cells. FAIL, no tilt.
- 13 Dec (run D, ~04:24 Berlin) PEAD x pre-event 20-day run-up (pead_runup.md, terciles, x40): sell-off minus run-up t +0.6 / +0.6 (live) and -0.6 / -0.3 (wide), clustered |t| <= 1.1, signs disagree between sets. FAIL, no filter.
- 13 Dec (run D, ~04:28 Berlin) PEAD x market trend (pead_trend.md, SPY vs SMA200 on the reaction day, x40): live names better in up-trends (t 0.8 / 1.6) but wide (t 0.8 / -1.3) and mid caps (t -1.4 / -2.7: better in DOWN-trends) disagree. No gate. FAIL.
- 13 Dec (run D, ~04:35 Berlin) inbox housekeeping: marked the obsolete 12 Dec 'pause regime agent' item done (task already off); corrected this run's inbox item time + text. Open high items: enable the paper engine workflow (13 Dec 01:14), IBKR Flex setup (12 Dec 12:50), workflows-off notice (12 Dec 12:08).
- 13 Dec (run D, ~04:42 Berlin) auct data integrity: TreasuryDirect TA_WS 30-year bond auctions (terms 30-Year, 29-Year 11/10-Month) 2005-26 = 234 dates; ALL are in auction_dates_30y.csv except 12 Nov / 10 Dec 2026 (csv older; both are in the engine's auctions_30y.json). Our extra 30 dates = 30y TIPS and odd-term reopenings (by design). The auct research and engine calendar use complete data.
- 13 Dec (run D, ~04:50 Berlin) tools/run_tests.sh: runs all 45 tests of tests.yml locally, 6 in parallel (~2.3 min; needs pip install alpaca-py pandas yfinance tabulate). All pass. Tests write logs/bf_live/<NY date>.log junk -> delete it before committing (save scripts only add research/mission).
- 13 Dec (run D, ~04:57 Berlin) bf_live.log: BF_NOLOG=1 skips the log file (print stays) - set in tests.yml and run_tests.sh, so tests no longer leave logs/bf_live/<date>.log junk. Live engine unchanged (env not set there). tests.yml now also triggers on tools/**, live_tomorrow.json and itself (shadow/scorecard/config edits get CI too). 45/45 pass locally.
- 13 Dec (run D, ~05:08 Berlin) equal-weight quarterly rebalance (m3_rsp_rebal.md, RSP-SPY around the 3rd Friday of Mar/Jun/Sep/Dec): days -5..-1 +20 bp (t 2.1) 2004-14 but -25 bp (t -1.8) 2015-26 = sign flip; after +1..+5 -10 / -12 bp (t -1.0 / -1.1). FAIL.
- 13 Dec (run D, ~05:13 Berlin) tools/basket_shadow.py back-run 2005-26: Sharpe 0.54 / 1.09 (05-15 / 16-26) = exactly m7_mrd_basket.md B4 at 0.05%/side. All 5 shadows (core, PEAD, option D, CFD, basket) now checked against their research.
- 13 Dec (run D, ~05:17 Berlin) tools/cfd_shadow.py back-run 2006-26 (after the running-month fix, retail financing, 3,000 USD): Sharpe 0.77 / 1.19, CAGR 12.0 / 20.9%, DD -17.5 / -16.4% vs research 0.77 / 1.20 (m7_cfd_engine_check.md h). Match.
- 13 Dec (run D, ~05:21 Berlin) tools/core_shadow.tme_run: same running-month fix as cfd_shadow (adds the trading days still to come, NYSE_HOL from cfd_shadow). Display was already finished-months-only, so no number changes; now consistent. core_shadow + replay tests pass.
- 13 Dec (run D, 04:26 Berlin) tools/watch_shadow.py back-run 2008-26 (per trade, 2008-16 / 2017-26): ung_thu short +29 / +19 bp (t 1.95 / 1.28), reit_me +31 / +18 bp (t 1.8 / 1.6), tip_me +18 / +11 bp (t 2.6 / 2.2). Consistent with the research near-misses (tip_me passes per-trade t but failed the +0.05 engine-Sharpe add-on rule next to tme). Watch list stays; judge with 2027 data.
- 13 Dec (run D, 04:27 Berlin) scorecard EXPECT 'engine' line: + live-code replay yardstick (2023-26 in-sample 48.5%/yr uncapped, ~41% with cap, Sharpe 1.57, DD -23%).
- 13 Dec (run D, 04:28 Berlin) tme instrument swap (m4_tme_tip_swap.md, core + tme, no cap): TLT 0.5 (live) 1.108 / 1.509; TIP 0.5 1.042 / 1.487; TIP 1.0 1.098 / 1.523; TLT+TIP 0.25 each 1.078 / 1.500; TLT 0.5 + TIP 0.5 1.158 / 1.541 (+0.05 / +0.03 for +0.5 gross). Keep VGLT 0.5. Also: data.sec.gov XBRL API is 403 / not allowed from here (no fundamentals route).
- 13 Dec (run D, 04:28 Berlin) auct live supplement check: TreasuryDirect 'upcoming' JSON reachable (13 rows; next long auction = 20y reopening 22 Dec); parse_upcoming keys (securityTermYear, competitiveAuctionCloseDate) still valid; no 30y listed yet -> [] is correct, engine uses auctions_30y.json (next 13 Jan).
- NEXT addendum (run D, 04:28 Berlin): all 5 shadows verified vs research (core, PEAD, option D, CFD, basket; watch list consistent). cfd/core shadow running-month fix. CI now triggers on tools/** + config; BF_NOLOG=1 for tests. Closed today too: PEAD x volume / run-up / market trend, RSP rebalance, tme TIP swap, XLK-alone. Option D ticket now (Nov signal): BUY 1 LYMS + 5 XEON (Nasdaq part 16% because QQQ vol is high; rotation in cash). Blocked: data.sec.gov API.
- 13 Dec (run D, 04:29 Berlin) option D sanity: Nasdaq weight only 16% because QQQ 21-day vol at the Nov 30 signal was 48% (real: 5 Nov -6.5%, 20 Nov -5.7%, 23 Nov +7.0%); now 41%. Not a data error - the vol-managed part works as designed (cuts exposure in turbulent markets). LYMS.DE ~100 EUR, IS04.DE ~2.86, XEON ~151.
- 13 Dec (run D, 04:29 Berlin) M4 band false-alarm check (m4_band_highvol.md; core shadow 2001-26, 3-month windows): P(drawdown < -12.5%) = 8% overall, 32% when the window starts with QQQ 21d vol > 35% (today ~41-48%), 10% at 25-35%, 4% below 25%; median 3-month return +4% in every group. Rule unchanged; scorecard m4_rule text now carries this caveat (a winter band break = review, not proof the edge is gone).
- 13 Dec (run D, 04:30 Berlin) core by volatility state (m4_band_highvol.md add-on, 2001-26): QQQ vol > 35%: core daily sd 1.83% (vs 0.83% calm), worst day -7.8%, Sharpe 1.25 (calm 1.22), MRD Sharpe 1.19 (calm 1.16). Edge holds in turbulent markets; only the swings are ~2x. No change.
- 13 Dec (run D, 04:30 Berlin) PEAD by QQQ vol state (pead_vol_state.md, x40): vol > 35%: live +4.1% (n 28), wide +3.5% (n 73) - not worse than calm (+3.0 / +1.2%), few events (~5/yr in high vol). Expectation only; no filter.
- 13 Dec (run D, 04:30 Berlin) option D started in high vol (m7_optd_highvol.md, 3-month windows 2006-26): QQQ vol > 35% starts: option D median +1.6%, p10 -5.0%, median DD -4.7% vs QQQ median +6.8%, p10 -8.1%, DD -11.2%. Option D gives up the rebound but halves the drawdown - fits a 1k EUR first account. For Felix: starting now means probably small gains, small swings.
- 13 Dec (run D, 04:32 Berlin) engine order load from the replay (m4_replay_orders.md, 2023-26): ~32 orders/month (mrd 24.6, auct 2.1, tme 2.0, pead 1.9, peadw 1.7, rot 0.1); 68% of trading days have >= 1 order. Yardstick for the scorecard fills once the engine runs. If the MOC switch is made later, consider p.moc for pead too (same 15:50 slippage issue).

## 13 Dec 2026 run E (worker, from 05:17 Berlin)
- ENGINE FIX tools/pead.load_releases: yfinance get_earnings_dates returns None WITHOUT an exception when Yahoo's page lacks the table. Seen live today: 10 of 346 names (KMX, MAS, MRNA, MOS, TTWO, UBER, UNP, VMC, VRSN, VLO) empty under parallel load, all fine on a re-fetch. Old code treated None as 'no releases' -> no retry -> a reaction-day stock could be skipped silently. Now None/empty counts as a fetch error -> one slow retry (new 90 s budget so the 15:50 steps are never delayed). Real run on 346 names: 58 s, 0 errors left. tests/test_pead.py +2 checks; all 45 tests pass. Pushed Sunday (market closed).
- ENGINE: bf_live.pead_refresh - releases are loaded at job start (~15:00 NY after hand-overs, earlier on a fresh start). A release whose reaction day is TODAY but had no EPS surprise at load (pre-open report not yet on Yahoo) is re-fetched once at the 15:50 decision (one per symbol per run, errors keep old rows). Before: such a stock was skipped as 'no EPS surprise yet'. tests/test_pead_refresh.py (5 checks) in tests.yml; 46/46 tests pass. Pushed Sunday.
- PEAD watch 14-25 Dec (pead_week.md, now sorted by time + history columns + retry on yfinance silent miss): ORCL (react Tue 15), LEN (Thu 17), GIS/ACN/CTAS/KMX (Thu 17 pre-open), MU/NKE (Fri 18), DRI (Fri 18), PAYX (Tue 22). Rule fired on ~1-13% of their past ~95 events each -> expect 0-1 PEAD trades this week. CHECK for a run on Thu 17 Dec after 15:50 NY: did pre-open reporters (GIS/ACN/CTAS/KMX) have 'Surprise(%)' in yfinance by 15:00 NY? (validates the refresh need).
- PEAD release-time check (yfinance stamps of the last 12 reports, 346 names, ~8,700 rows): 16:00 39%, 06:00 30%, 07:00 20%, 08:00 8%, 17:00 1% -> 98% unambiguous. Ambiguous 12:00-15:00 stamps ~0.5% (e.g. AXP 2022-10-21 13:00 was really pre-open -> engine would judge the next day). Same stamps fed the research events, so engine = research. No change.

## Analyst upgrade/downgrade drift (13 Dec 2026, worker run E) - FAIL - m3_analyst_drift.*, analyst_events.csv.gz
- NEW data source: yfinance Ticker.upgrades_downgrades (timestamped broker rating changes, 2012-26; 346 names, 21,247 up/down events after one-per-day dedup).
- Entry at the first close after the event, hold 5/20/40d, excess vs SPY after 0.10%, minus same-stock baseline, month-clustered t.
- Day-0 move +1.2..1.6% (up) / -1.2..-1.8% (down) -> timing right, the news is priced the same day.
- Afterwards no drift: upgrades edge -0.29..+0.54% (t_cl -1.65..1.84, signs flip by period/universe); downgrades: live 2012-18 -0.23% at 5d (t_cl -2.5) but unseen names +0.2..+0.76% (reversal, t_cl <= 1.5). No rule passes in both periods and universes. Closed; no PEAD x analyst filter either (no standalone drift).
- PEAD x same-day analyst change (pead_analyst.md; rule-fired events 2012-26, rating change known by 15:50): up>=1 minus none = -0.9 / +6.1 (live 12-19 / 19-26), -0.2 / +0.6 (wide); quarter-clustered t -1.1..1.0. No filter. Downgrade on the reaction day: x40 negative in 3 of 4 cells but only 12 events total -> watch only.

## Net share issuance / buybacks (13 Dec 2026, worker run E) - FAIL - m3_net_issuance.*, shares_monthly.csv.gz
- NEW data: yfinance get_shares_full (2015-26, 319 of 346 names), split-adjusted, 12m change lagged 1 month; long lowest-issuance decile (avg -8.9%/yr shares), monthly, 0.05%/side.
- 2017-21 / 2022-26: low-issuance minus EW +1.1 / +1.2%/yr, t 0.34 / 0.47; high issuers did BETTER than buyback names (low-high t -0.76 / -0.23). No edge in today's large caps. Closed.
- tools/pead_shadow.upcoming (scorecard 'upcoming earnings' table): same yfinance silent-None retry as pead.load_releases. Matches pead_week.md for 14-23 Dec. test_pead_shadow passes.
- Scorecard: new 'PEAD live gap vs official open gap' section (bf_scorecard.pead_live_gaps / pead_gap_check). The engine's gap uses the first IEX 5-min bar open; research used the official open. Shows mean |diff| and how often both sit on the same side of 5%. Judge after ~10 PEAD decisions; if same-side < ~90%, take the open from the SIP daily bar instead. 2 test checks; scorecard run OK.
- BLOCKED (permission guard, not retried): Wikipedia page-view attention test (Wikimedia REST + Wikidata ticker map were reachable). Path dropped.
- PEAD 15:50 vs end-of-day rule on REAL recent events (pead_1550.md; 292 events 19 Oct - 9 Dec 2026, 5-min consolidated bars): first-5m-open gap vs official open |diff| mean 0.11 pp (median 0), same side of 5% 99.7%; 'held' agrees 94% on |gap|>=3% events; full rule 99.7% (EOD fires 11, 15:50 fires 12, both 11; extra = ETSY 28 Oct, faded in the last 10 min, -1.2%). Close vs 15:50 price on fired events -0.10% (n 12) -> entry timing costs ~nothing. PEAD 15:50 execution = research. (IEX-vs-consolidated part stays for the scorecard check.)
- PEAD recent events Jul-Dec 2026 (rule fired, 40d or to date, vs SPY after 0.10%): pead sleeve (107 names) n 13 avg -0.75% (t -0.3); peadw strong (other 239) n 17 avg +5.95% (t 1.9; TWLO/TEAM/OKTA +24..31%); weak events not traded on 239 n 7 avg -6.8%. Supports the strong-event tilt; live-107 sleeve flat lately (as research said for 2020-26). Expectation only (no capacity limits, partly in-sample), no change.
- PEAD 107-list weak events (gap 5-10% and surprise < 10%) per trade x40 after 0.10%: +1.41 / +1.47 / +1.49% (04-12 / 13-19 / 20-26, t 0.8-1.4, n 38-57) vs strong +3.5 / +4.4 / +2.9%. Weak stays positive in all 3 periods -> keep w_weak 5% on the live list (strong-only stays for peadw). No change.
- Analyst INITIATIONS (same data, entry at the first close after, 20d excess vs SPY minus the stock's trailing 2y 20d average, month-clustered t): Buy-type -0.31 / -0.18% (t -1.7 / -0.4, n ~2,700 each half 12-19H1 / 19H2-26), Hold -0.23 / -0.23, Sell-type -0.19 / +1.89% (t 0.1 / 2.7, n ~280; one half only, contrarian). FAIL. Analyst-data path closed.
- Earnings-date timing (report >=8 days earlier / later than a year ago; event files 2004-26, ~30k events, x40 vs SPY): early minus same t -0.4 / -1.95 / +0.55, late minus same t 0.7 / 1.4 / 0.2 (04-12 / 13-19 / 20-26); 'late = bad news' not seen. Fired PEAD events by timing: early n 12-21, sign flips. FAIL, no filter.
- 13 Dec 07:22 stock-level calendar-month seasonality on the 346 live names (m3_stock_season.md, top decile vs EW): excess +4.4/+3.4%/yr t 1.85/1.27 but beta 1.12; beta-adj alpha t 1.08/0.55 -> FAIL. Closed (run F).
- 13 Dec 07:22 low-vol anomaly on the 346 live names (m3_lowvol_stocks.md, lowest 126d-vol quintile monthly): Sharpe 0.99/0.83 vs EW 0.89/1.03, alpha vs EW t 1.38/0.03 -> FAIL (run F).
- 13 Dec 07:25 earnings spillover to 10 most-correlated peers (m3_peer_spill.md, 2,779 big-gap events): signed peer drift -0.22/+0.23/-0.00% over 20d, signs flip -> FAIL (run F).
- 13 Dec 07:28 DEEPER CHECK ROT on unseen 1975-2004 (m3_rot_history.md; synthetic 10y bond from DGS10 + gold monthly averages, calibrated vs real IEF/GLD 2005-26: 0.52 vs 0.51): ROT Sharpe 0.31 t 1.67 (1990-2004: 0.07), 50/50 with market +0.04 Sharpe vs +0.22 recently. Keep on paper at 0.5, expectation cut, no weight increase (run F).
- 13 Dec 07:29 DEEPER CHECK tme on 1962-1985 (m3_tme_1962.md, DGS10/DGS20): no month-end rally before 1986 (t ~0), strong after (t -2.2..-4.7) -> fits the index-rebalancing flow cause; keep tme, watch for index-rule changes (run F).
- 13 Dec 07:29 DEEPER CHECK option D on 1975-2004 proxy (m7_optd_history.md; FF market, vol target 10%, synthetic bond+gold rotation): Sharpe 0.62/0.45 vs market 0.58/0.50, DD -15/-10 vs -30/-45, CAGR 1-4 pts lower; rotation beats cash in 2 of 3 periods -> keep option D unchanged (run F).
- 13 Dec 07:30 DEEPER CHECK auct on 1979-2001 (m3_auct_1979.md; fiscaldata 30y auctions, 74 with DGS30 data): pre-auction 5d yield change +3.2/-1.0 bp vs normal (t 0.7/-0.5) -> no effect before 2003; auct = recent-regime only, least-proven sleeve (run F).
- 13 Dec 07:32 DEEPER CHECK MRD on ^NDX 1986-98 (m1_ndx_1986.md): Sharpe -0.85 (index autocorr +0.1..+0.3 then); yearly corr(autocorr, MRD) -0.79. Gate autocorr<0 FAILS (QQQ 16-26 1.14->0.86) -> scorecard ALARM line mrd_autocorr (>+0.10 = review), today -0.09 (run F).
- 13 Dec 07:33 PEAD late entry k=0..10 days (pead_late_entry.md, 1,419 live-rule events): strong events keep ~80% at k=1-3, ~70% at k=5-10 -> confirms pead_late.md; keep 1-day catch-up, no multi-day catch-up code (run F).
- 13 Dec 07:33 MRD sizing by trailing autocorr bucket (m1_ndx_1986.md): not monotonic inside 2001-26 -> no sizing rule, alarm only (run F).
- 13 Dec 07:35 gold calendar-month seasonality (m3_gold_season.md; gold monthly avg 1975-2026 + GLD): best months of 1975-2000 (Jan/Sep/Oct) on GLD 2005-26 diff t 0.75/1.89, faded since 2016 -> FAIL (run F).
- 13 Dec 07:35 tme refunding months vs others (m3_tme_refund.md): no difference (t +0.8/-0.5, flips) -> no month-type sizing (run F).
- 13 Dec 07:36 M7 decision from F7: if the CFD engine ever goes real, start with MRD-QQQ + tme only (leave-one-out 0.78/1.15 vs 0.81/1.24 with auct); auct has no pre-2003 support -> add it only after 2027 forward proof. cfd_shadow already reports legs separately, no code change (run F).
- 13 Dec 07:36 tme quarter-end vs other months (m3_tme_qend.md): no difference, sign flips -> no change (run F).
- 13 Dec 07:39 TIPS vs IEF by 3m breakeven momentum (m3_tips_rot.md, FRED T10YIE): +0.75/-0.26 %/yr vs 50/50, t 0.95/-0.44 -> FAIL (run F). Also: Cboe P/C file still frozen at Oct 2019; stooq blocks scripts (no delisted data).
- 13 Dec 07:40 tools/cfd_shadow.py: report now also shows 'MRD+tme only' total + DD (the planned real-money start without auct); test added in tests/test_cfd_shadow.py, PASS (run F).
- 13 Dec 07:41 DATA CHECK auct dates: research/mission/auction_dates_30y.csv vs fiscaldata auctions_query (2003-Oct 2026): all 260 fiscaldata 30y auctions present; 4 extra CSV dates (2007-08/11, 2008-08/11) are real 30y reopenings that fiscaldata labels '29-Year 9-Month' -> CSV correct. fiscaldata lags (no Nov/Dec 2026 rows) -> keep the Treasury PDF as the source for future dates (run F).
- 13 Dec 07:42 FOMC window in safe assets (m3_fomc_gold.md): GLD/TLT up, UUP down on day -1..0 in both halves; unseen assets 7/8 signs right; GLD+TLT basket net t 0.99/2.48 -> WATCH; frozen as fomc_safe in tools/watch_shadow.py (2027 Fed dates) + tests (run F).
- 13 Dec 07:43 fomc_safe unseen 1994-2004 (m3_fomc_safe_1994.md; 89 FOMC dates from Fed historical pages -> fomc_dates_1994_2004.csv): 30y yield -1.2 bp vs normal (t -1.8), 10y t -1.3, dollar t -0.9 right sign; gold wrong (t -0.6, n 36) -> still WATCH, bond leg is the part to watch (run F).
  (note: m3_fomc_bonds.md already found FOMC-DAY bonds/gold WEAK; the 2-day window is a variant of that -> treat fomc_safe as data-mined until 2027 proves it; worth <1%/yr even if real.)
- 13 Dec 07:44 PEAD feed health (all 346 live names, yfinance get_earnings_dates, 3 tries): 346/346 load; only FDX lists no date after 28 Oct 2026 (no upcoming date on Yahoo) - engine re-fetches at run time, nothing to fix; check FDX in the scorecard 'upcoming' table this week (run F).
- 13 Dec 07:45 DEEPER CHECK option D equity half (vol-managed, m7_volman_1927.md, Ken French 1927-2026): Sharpe >= B&H in 3/4 eras, max DD about halved in every era (1929-32: -49 vs -84) -> option D equity half confirmed as drawdown tool (run F).
- 13 Dec 07:46 mrd_autocorr alarm back-check: fires on 1.4% of days since 1999 (2015 + early 2016), 2015 = MRD's worst modern year (-12.7%) -> rare and sensible. Also optd_ticket.py run OK (BUY 1 LYMS + 5 XEON, fees ~2.80 EUR) (run F).
- 13 Dec 07:47 ROT with a 30y (TLT-like) bond leg 1978-2001: Sharpe 0.49 / -0.06 -> confirms ROT weak before 2005 (m3_rot_history.md) (run F).
- 13 Dec 08:30 intraday momentum (m3_intraday_mom.md; 1h bars 730d, first hour -> last half hour 15:30-16:00, fits the engine window): 8 ETFs, gross <= 3 bp/day, SPY sign negative (t -2.4 = reversal), net of 0.06% all negative -> FAIL (run G). Also: full CI test list green locally after pip install (run G).
- 13 Dec 08:36 macro-signal timing (m3_macro_signals.md; FRED DFII10 real yield, 10y-2y slope, 10y yield momentum; monthly, L=1/3/6): GLD when real yield fell Sharpe 0.41-0.54 vs B&H 0.58/0.65 (2004-14/2015-26); TLT on bull flattening or falling yields 0.16-0.48 / -0.33..0.16 vs 0.65/0.01. Never better than B&H in both halves -> FAIL; ROT (price momentum) stays (run G).
- 13 Dec 08:50 scorecard rerun (Sunday, workflows still off): runs clean, fomc_safe watch line now shown, MRD autocorr -0.09 (normal) (run G).
## FINRA short interest (13 Dec 2026, worker run G) - FAIL - pead_short_interest.*, m3_short_interest_xs.*, short_interest_finra.csv.gz
- NEW data: api.finra.org consolidatedShortInterest (free, no key, POST with symbolCode filter; 2017-12 to 2026-11, twice a month; 73k rows for 346 names). Use settlement + 10 days as known date.
- PEAD x short interest (rule-fired events, x40, quarter-clustered): high-minus-low days-to-cover live +4.2 / -4.4 pp (2018-22H1 / 22H2-26, t -0.5 / -1.7), wide +4.4 / -0.8 (t 2.35 / -0.45); SI % change also flips. No filter.
- Cross-section (monthly quintiles, 0.05%/side): low-DTC minus EW -0.5 / +5.6 %/yr (t -0.2 / 2.0), high-DTC +3.6 / -1.2 (t 1.8 / -0.6), signs flip; SI-change Q1-Q5 -5.8 / +1.6. FAIL. Closed.
- 13 Dec 07:35 UTC intraday-momentum + macro-signal tests above also run G.
## Primary-dealer Treasury positions (13 Dec 2026, worker run G) - FAIL - m3_dealer_pos.*, nyfed_pd_*.json
- NEW data: NY Fed primary dealer statistics API (markets.newyorkfed.org/api/pd/get/<keyid>.json, free; total + 7-11y coupons weekly from 2013, >11y buckets only from 2022).
- 4-week change in dealer net position (52w z) -> next 5 days TLT/IEF after the Thursday release: high-minus-low tercile +20.5 / -3.9 bp (TLT, 2013-19 / 2020-26, t 0.83 / -0.15); 7-11y bucket +23.9 / -1.4 (t 0.94 / -0.05). Nothing in 2020-26. Closed.
- 13 Dec 07:55 UTC tools/pead_shadow.py: scorecard PEAD line now also shows 'if hedged with a same-size SPY short' P&L (forward check of open path 'PEAD hedged'); judge after ~20 closed trades; tests added (test_pead_shadow), PASS (run G).
- 13 Dec 08:05 UTC ENGINE (run G, from an independent review of the last 36h of bf_live changes: no logic bugs found): startup robustness - a transient Alpaca error in get_clock/get_account/get_all_positions before the main loop used to crash the job without hand-over (day lost, due exits skipped). main() now retries startup up to 3x (fresh engine, waits 60/180 s); a crash after the loop started is re-raised at once (no double orders). Startup is order-free (checked). tests/test_startup_retry.py (6 checks) added to tests.yml; all 47 tests pass. Review also flagged (unverified, left as is): phantom ledger records after late order rejects (auct_last blocks catch-up), auct can be cut to 0 by the 1.9x gross cap without a loud warning.
- 13 Dec 08:15 UTC ENGINE (run G): phantom ledger records (entry accepted, then rejected; flagged by the review) are dropped at startup in adopt_open when from an earlier day and not held; auct_last cleared so the auction catch-up can retry. Before: a phantom PEAD record blocked one of 5 shared slots for 40 days. Live only (DRY skips). tests/test_phantom.py (8 checks) in tests.yml; 48/48 tests pass.
## PEAD with point-in-time S&P 500 membership (13 Dec 2026, worker run G) - DEEPER CHECK - pead_pit.*, sp500_members_wiki.csv
- Wikipedia current S&P 500 list 'Date added' splits rule-fired events into member-at-event vs joined-later; each group gets its own same-stock any-day baseline.
- pead (107): member edge +0.4/+0.9/+1.6% (04-12/13-19/20-26; strong +0.6/+1.4/+2.0), t_cl <= 1.5 -> still positive, smaller than pead_surv.md.
- peadw (239 strong): member edge +1.1/+1.3/-1.0% (t 1.5/1.0/-1.2); its 2020-26 plus came from not-yet-member events (survivorship). Expect ~0 from peadw; keep on paper as forward test, drop if nothing after ~30 trades. No engine change today.
- Also checked: watch_shadow FOMC 2027 dates = Fed calendar (8 meetings, fetched 13 Dec).
- 13 Dec 08:35 UTC capacity sim with PIT baselines (pead_pit_sim.md; edge %/yr of account, 04-12/13-19/20-26): pead only -0.57/+2.44/+1.23, live pead+peadw -1.51/+2.69/+0.40, peadw capped at 2 slots +0.10/+3.55/-0.71. peadw now FAILS the 'better in all 3 periods' rule that added it (worse in 2 of 3), but capacity sims are noisy -> no engine change on a Sunday; scorecard expectation text updated. DECISION RULE: if peadw paper trades are flat after ~30 trades, remove the sleeve (config + tests test_pead_wide/test_pead_replay + shadows).
- 13 Dec 08:40 UTC PIT check of the PEAD size tilt (pead_pit_tilt.md, member-at-event only): strong minus weak x40 live107 +1.1/+1.8/+1.4 (t_cl -0.2/1.3/1.2), wide +-0.2/+2.7/+0.4 -> strong >= weak in 5 of 6 raw diffs; tilt keeps its direction after survivorship, weak evidence. No change (run G).
## PEAD on later-removed S&P 500 names (13 Dec 2026, worker run G) - DEEPER CHECK, expectation cut - pead_removed.*, sp500_changes_wiki.csv, pead_events_removed.csv
- NEW data: the S&P 500 changes table is gone from today's Wikipedia page; the Dec 2025 revision (oldid 1329075976, via w/index.php?oldid=) still has it (388 changes 1976-2025). 326 removed tickers since 2005 not in today's index; 132 have yfinance earnings dates, 88 with events inside their membership.
- Rule-fired member events on removed names: x40 +2.26 / -1.55 / -8.22% (04-12/13-19/20-26, t_cl 2.2/-0.2/-2.6; n 78/88/35).
- Mixed with current-member events (pead_pit.md) in rough proportion: +2.35 / +0.97 / -0.25% per trade -> PEAD in S&P 500 stocks ~0 since 2020 once survivorship is handled. Expectation for the paper PEAD sleeves cut to ~0..+1%/trade. No engine change (paper forward test decides); PEAD not a real-money candidate.
- 13 Dec 09:10 UTC S&P 500 additions (m3_sp500_adds.md; Dec 2025 Wikipedia changes table, 252 adds 2005-25 with prices): pre-effective run-up +1.3/+1.1%, then 20d after the index-buy close -2.1/-0.9% vs SPY (t -2.2/-1.4); 60d flips (-1.5/+0.9). Same sign at 20d but weak lately; a 10% short sleeve would make ~0.1-0.2%/yr -> FAIL (too small), watch only (run G).
- 13 Dec 09:20 UTC engine with vs without PEAD (m4_engine_pit.md): Sharpe 1.17/1.67/1.53 (live, PEAD from the biased member sample) vs 1.34/1.34/1.60 without PEAD (2005-12/13-19/20-26); CAGR 27.6/27.5/45.7 vs 23.0/15.7/37.2; DD -22.5/-19.5/-23.9 vs -17.9/-15.6/-21.9. Even biased, PEAD lowers Sharpe in 2 of 3 periods (adds beta 0.3); point-in-time it is ~0. Honest engine base = without PEAD: monthly p10 -2.3%, median +1.5%, p90 +6.3%. DECISION RULE (no change today): if after ~20 closed paper PEAD trades the mean excess is <= +1%, remove pead+peadw from the paper config (frees gross room for MRD/tme/auct). (run G)
- 13 Dec 09:30 UTC S&P 500 deletions, still-listed names (m3_sp500_dels.md, 97 with prices): 2005-14 rebound +11.6% / 20d (n 16, t 2.4, tiny and survivor-picked: only names still trading today), 2015-25 -1.4% (n 81, t -1.0). No rebound lately -> FAIL (run G).
- 13 Dec 09:45 UTC ENGINE (run G): config flag "off": true on a sleeve -> enter() makes no new entries (log line), exits of held positions unchanged (they never go through enter()). Lets the PEAD decision rules wind a sleeve down with a one-line config change. tests/test_sleeve_off.py (4 checks) in tests.yml; 49/49 pass. No sleeve is off today.
- 13 Dec 09:55 UTC tools/pead_shadow.py: scorecard PEAD section now prints a 'PEAD decision rules' line (closed trades + mean excess per sleeve; says RULE HIT when pead+peadw mean <= +1% after 20 closed, or peadw <= 0 after 30); shadow skips sleeves with off: true (matches the engine). 3 test checks added, test_pead_shadow/test_pead_replay/test_bf_scorecard pass (run G).
## M7: IBKR fractional shares for option D (13 Dec 2026, worker run G) - tools/optd_ticket.py --fractional
- IBKR fraction-eligible list (www.ibkr.com/download/fracshare_stk.csv, public, fetched 13 Dec): XNAS (Xetra IBIS2), IS04 (Xetra IBIS2), 4GLD (Xetra), XEON (Xetra), EXXT, SXRV, EQQQ eligible; LYMS NOT eligible; SXRC only on gettex. (EU retail still cannot buy US ETFs.)
- Whole shares at 1,000 EUR: today's preview = 1 LYMS (10% vs 18.3% target) + 5 XEON, ~144 EUR idle. Fractional (XNAS 3.197 + XEON 5.374): on target, ~6 EUR idle, same 2 orders / ~2.80 EUR fees. XNAS tracks QQQ-in-EUR -0.18%/yr vs LYMS -0.11% (m7_hedge.md) - 0.07%/yr worse, far smaller than an 8-pt weight miss.
- optd_ticket.py --fractional uses MAP_FRAC (XNAS/IS04/4GLD/XEON, 3-decimal shares); default whole-share LYMS ticket unchanged. 5 test checks added, PASS. Felix must confirm 'Trade in Fractions' permission in IBKR (Settings -> Trading Permissions) before using it.
- 13 Dec 09:55 UTC MRD by VIX9D/VIX at entry (m1_mrd_vix9d.md; NEW data Cboe VIX9D 2011+, cdn.cboe.com reachable): inverted short end +9.7 vs +6.5 bp/day (2011-18, t 0.5), +62 vs +11 bp (2019-26, t 4.3 pooled over 3 correlated ETFs, ~2.6 by day). Same sign, but first half ~nothing and the 2019-26 gap is 2020/2022 panics -> no size tilt (fails both-halves rule); consistent with 'MRD earns on panic, never add risk-off filters'. Watch (run G).
- 13 Dec 10:10 UTC Nasdaq-100 changes (m3_ndx_recon.md; NEW: Wikipedia Nasdaq-100 revision 29 Dec 2025 oldid 1330182941 has the changes table 2007-25 -> ndx_changes_wiki.csv; 'Nasdaq-100 reconstitution history' no longer blocked). Annual December recon, excess vs QQQ: adds after the 2nd-Friday announcement +0.9/+0.7% (t 1.1/0.8), post-effective 20d +1.8/-0.4; deletions -0.3/+1.3, +2.2/+0.8 -> nothing tradable (also not for the 21 Dec 2026 recon). Ad hoc adds +2.8/+4.6% in the 6 days before effective (t 3.2/2.4) but the window contains the unknown announcement pop -> not tradable without announcement dates. FAIL (run G).
- 13 Dec 10:15 UTC caveat to pead_removed: data mostly for market-cap demotions; M&A removals (takeover premium) mostly missing -> combined 2020-26 -0.25% is too pessimistic; fair range ~0..+1%/trade (unchanged expectation) (run G).
- NOTE (run G): the '13 Dec HH:MM UTC' stamps in run G lines above ran up to ~1.5 h ahead (guessed); git commit times are correct (run G = 08:17-09:35 Berlin). Doc log stamps corrected to commit times.
- 13 Dec 09:34 Berlin: option D decision frequency (m7_optd_freq.md, 1k EUR, 1.40 EUR/ticket, band 10 pts): monthly (live) Sharpe 0.97/0.85 vs every 2 weeks 0.72/0.69 vs weekly 0.71/0.69 (2006-15/2016-26), CAGR 10.1/9.3 vs ~7.2-7.4 -> keep monthly (run G).
- 13 Dec 09:35 Berlin: tme by bond implied vol (m3_tme_bondvol.md; NEW Cboe VXTLT 2004+): window TLT +43/+48 bp (high/low vol, 2008-16), +38/+20 (2017-26), diff t -0.2/+0.8 -> no size tilt; tme works in both regimes (run G).
- 13 Dec 09:36 Berlin: auct by bond implied vol (m3_auct_bondvol.md, VXTLT): high-vol windows better in both halves (+48/+65 vs +12/+8 bp same-day vol; tradable lag-1: +42/+60 vs +18/+12, diff t 0.7/1.5), terciles not monotonic (+29/-6/+71) -> no tilt, WATCH mid-2027 (run G).
- 13 Dec 09:36 Berlin: ROT months by implied vol of the pick (m3_rot_vol.md; Cboe GVZ/VXTLT): high-vol +0.10/+0.85% vs low-vol +1.30/+0.82% next month (2008-16/2017-26, t -1.0/0.0) -> no tilt (run G).
- 17 Dec 05:50 Berlin (run H) NEW Cboe data (cdn.cboe.com, needs curl -L): VVIX 2006+, COR1M/COR3M implied correlation 2006+, DSPX 2014+,
  VIX3M 2009+, VXN 2009+. m3_cboe_new.md: pooled MRD entries look much better when VVIX/COR1M/COR3M are above their 1y median (t 2-4 both halves)
  but QQQ 20d timing = nothing. m3_cboe_tilt.md (day level, controlled for VIX): COR1M adds beyond VIX (t +2.43/+1.96) but a same-average-size
  tilt (1.5x/0.5x) gives Sharpe +0.10/+0.00, DD worse (-21/-24 vs -16/-19) -> FAIL (it is vol scaling: more return, same Sharpe). COR3M/VVIX FAIL. WATCH COR1M.
- 17 Dec 05:40 Berlin (run H) tme fading check (m3_tme_decay.md, TLT 2002-26): 2003-14 +40 bp/window t 3.4, 2015-26 +29 t 2.8, but 2022-26 +15 t 0.85
  and 2026 = first negative year since 2004 (-17 bp/day vs other days; Jun-Sep 2026 all negative). Position table: in 2019-26 the gain spread to
  days -6..-4 and the last day weakened (+5 vs +31 bp in 2003-10) = possible front-running. Keep on paper (still strongest by mechanism),
  but real-money/CFD expectation cut to ~+15 bp/window. Decision rule: if the 6 paper windows Dec 2026-May 2027 sum < 0 -> review (no refit to a wider window).
- 17 Dec 05:38 Berlin (run H) auct fading check (m3_auct_decay.md, short TLT days -4..0, 2006-26): steady ~+30 bp/window in every era
  (2010-16 +33 t 1.8, 2017-22 +29 t 1.5, 2023-26 +29 t 1.1), 2026 +6 bp (12 windows). Not fading, just noisy (sd ~110 bp/window). Keep.
- 17 Dec 05:42 Berlin (run H) ROT per year (m3_rot_recent.md): 2006-15 Sharpe 0.63 corr -0.13 (MRD 0.66 -> 0.95 with ROT); 2016-22 Sharpe 0.10
  (adds nothing); 2023-26 Sharpe 0.96 but held IAU ~95% of days and corr with MRD turned POSITIVE (+0.13; 2024-26 +0.10..+0.19) -> ROT is
  now mostly a gold trend bet, not a hedge; 2026 -5.3%. Keep (MRD+ROT 1.42 vs 1.19 in 2023-26) but do not count on it as crash protection.
- 17 Dec 05:47 Berlin (run H) option D sized by implied vol VXN instead of 21d realized (m7_optd_vxn.md; target 0.19 matched on 2010-16):
  unseen 2017-26 Sharpe 0.92 -> 0.90, DD -17.9% -> -20.2% (2022 worse) -> FAIL, keep realized vol. Today VXN 30.5% < realized 40.9%.
- 17 Dec 05:52 Berlin (run H) option D quarterly / wider bands (m7_optd_quarterly.md): quarterly worse in both halves (Sharpe 0.68-0.72 vs 0.85
  in 2016-26, DD -22% vs -18%); band 15/20 = no robust gain. Monthly + band 10 (live) stays. Frequency question closed both ways (with G22).
- 17 Dec 05:58 Berlin (run H) 30y auction QUALITY (m3_auct_quality.md, NEW fields from fiscaldata: bid-to-cover, primary-dealer share, 209 auctions
  2006-26 -> auctions_30y_quality.csv): after a weak auction the next pre-auction short is NOT stronger (t +0.05/-1.53, -0.15/-0.62), and TLT
  days +1..+3 after a weak auction show no follow-through (t -1.3/-0.5). FAIL, auction-quality path closed. auct stays flat-sized.
- 17 Dec 06:00 Berlin (run H) NEW tool research/mission/pead_preopen_check.py (appends to pead_preopen_check.md). Today's PEAD-universe reporters:
  pre-open ACN, CTAS, GIS, KMX (08:00 NY), after-close MU, NKE. Baseline logged 23:37 NY (all MISSING, as expected).
  OPEN for any run between 15:00 and 21:50 Berlin today: `python research/mission/pead_preopen_check.py` and commit -> if the 4 pre-open
  names still show MISSING after ~14:00 NY, the 15:50 re-fetch is the only safety net (then look at a second source).
- 17 Dec 06:05 Berlin (run H) tme shift check on 8 bond ETFs (m3_tme_shift.md): live block (last 3 days) beats the early block (days -6..-4)
  on 8 of 8 ETFs in 2019-26; live block still t 2.4-5.2 on IEF/AGG/BND/TIP/GOVT/SHY in 2019-26 (TLT 1.6, VGLT 1.9). The TLT 'shift' was noise;
  effect intact across the curve, weakest at the long end lately. Keep window as is (no refit). Softens H3: 2026 TLT loss = long-end noise.
- 17 Dec 06:09 Berlin (run H) tme on IEF instead of VGLT (m3_tme_ief.md): IEF 1.0 (same duration dollars) core+sleeve Sharpe +0.007 / +0.025
  vs live (2003-14 / 2015-26), 2022-26 +1.85 vs +0.79 %/yr, but doubles gross (1.0 vs 0.5) -> below the +0.03 rule, keep VGLT 0.5.
  Re-check if the long end stays weak through mid-2027 (a split VGLT 0.25 + IEF 0.5 is the fallback, gross 0.75).
- 17 Dec 06:14 Berlin (run H) variance risk premium timing (m3_vrp.md; VIX-21d realized for SPY 1994-2026, VXN for QQQ 2010-26): 21d fwd
  t +0.5/+0.5 (SPY), +1.2/+1.3 (QQQ); 63d flips sign; in/out timing Sharpe below buy & hold in 3 of 4 halves. FAIL. (Today VRP deeply
  negative: realized vol far above implied, -10 pts on QQQ.)
- 17 Dec 06:25 Berlin (run H) watch_shadow.mrd_cor1m (+ test): nightly scorecard now logs MRD entry-day results split by COR1M high/low from
  14 Dec 2026 (forward record for the COR1M watch). Jun-Dec 2026 (inside research data): high 21 days +113 bp, low 45 days -32 bp.
- 17 Dec 06:32 Berlin (run H) unseen check of the COR1M watch (m3_rcorr_mrd.md): proxy = 21d realized avg correlation of 9 sector SPDRs (70%
  agreement with hiCOR1M). Beyond VIX: 2000-06 +0.8 bp t 0.06, 2007-16 t 0.78, 2017-26 t 1.02 -> no support before 2006 and the realized
  proxy is weak everywhere. COR1M stays watch-only, lower priority; no tilt.
- 17 Dec 06:40 Berlin (run H) auct nominal vs 30y TIPS windows (m3_auct_tips30.md): nominal 2006-15 +27 bp t 1.4, 2016-26 +39 t 2.3 (130 windows);
  TIPS 30y 2006-15 +44 t 1.1, 2016-26 +4 t 0.1, 2021-26 -18 (12 windows). Still flat -> keep the pre-registered mid-2027 decision (drop TIPS
  dates from auctions_30y.json + auction_dates.py ROW/upcoming filter + test_auct if still flat). Not changed now: ~2 windows/yr, EV ~0, engine risk.
- 17 Dec 06:48 Berlin (run H) IBKR fraction list re-checked (www.ibkr.com/download/fracshare_stk.csv, 17 Dec): XNAS, IS04, 4GLD, XEON (Xetra IBIS/IBIS2)
  still fraction-eligible, no scheduled ineligibility date; SXRV also eligible (Nasdaq-100 acc alternative). optd_ticket.py --fractional stays valid.
  Basket shadow -1.2% vs MRD +1.05% since 14 Dec checked: real (AAPL/MSFT/AMZN/GOOGL lagged semis on 15-16 Dec), no bug.
- 17 Dec 06:55 Berlin (run H) FOMC minutes day (m3_fomc_minutes.md, 174 minutes days 2005-26): 0 of 5 ETFs pass; QQQ/SPY +38/+28 bp only in
  2016-26 (t 1.8/1.6; ~0 in 2005-15), TLT flips sign. FAIL, minutes path closed.
- 17 Dec 07:05 Berlin (run H) Wikipedia attention test (m3_wiki_attention.py, written, NOT run): Wikimedia pageviews API answered once, then
  429 'too many requests' for every try (3 ways: wikimedia.org REST with 2 User-Agents + 45 s waits, en.wikipedia.org path = 404). Shared
  proxy IP likely rate-limited. A later run can retry once (script caches to wiki_pageviews.csv); do not hammer it.
- 17 Dec 07:12 Berlin (run H) tme on yields (m7_tme_5y_recent.md, FRED DGS5/DGS30, last 3 days): 5y -2.9/-3.5/-3.5 bp (t ~-4) in 1986-2005/
  2006-15/2016-21, but 2022-26 -1.8 (t -1.5) and 2026 +0.6; 30y 2022-26 only -0.6. Weakening since 2022 on the whole curve (5y holds best ->
  supports 5YY for the M7 futures route). Same review rule as H3 (Dec-May paper windows).
- 17 Dec 07:20 Berlin (run H) Wikipedia fear attention RAN on retry (m3_wiki_attention.md; NEW data cached in wiki_pageviews.csv: daily views
  2015-07..2026-12 for Recession / Stock_market_crash / Bear_market / Stock_market; API works with a mail-style User-Agent, slow pace).
  Top-decile attention days: QQQ next 5d t -0.30 / +1.06; MRD entries beyond VIX t -0.40 / +1.57 (signs flip). FAIL.
- NOTE (run H): the 'HH:MM Berlin' stamps in run H lines above (05:38 .. 07:20) ran ahead; git commit times are correct (run H items 05:28-05:55). From now: stamp = output of TZ=Europe/Berlin date.
- 17 Dec (run H, commit time) NEW data: Cboe daily market statistics JSON (cdn.cboe.com/data/us/options/market_statistics/daily/<date>_daily_options)
  still publishes the EQUITY PUT/CALL RATIO daily -> fills the 2019-26 gap (cboe_equity_pc.csv, 1809 days). TRUE OOS test of the P/C contrarian
  (m3_pc_oos.md, same rule as 12 Dec): 5d SPY t -0.65, QQQ -0.51 in 2020-26 (was +2.9/+3.1 in 2013-19) -> FAIL, closed.
  MRD x P/C (m3_pc_mrd.md): pc z > 1 entry days better beyond VIX in all 3 periods (+20/+12/+47 bp, t 0.9/0.9/1.6) but a 1.5x tilt
  (MRD gross capped 1.0) adds Sharpe only +0.01/+0.05/+0.01 -> no change; watch (consistent sign).
- 17 Dec (run H) how often does the tme review rule fire by pure chance? TLT window sd ~124 bp (2015-26). With a true edge of +15 bp/window,
  6 windows sum < 0 with p ~0.37 (p ~0.26 at +29 bp). auct: 13 windows at +30 bp still lose in sum p ~0.16. -> a review hit is NOT a stop;
  only switch tme off if 12+ windows (Dec 2026-Nov 2027) are negative in sum (p ~0.18 if the edge were +29 bp, ~0.32 at +15 bp).
- 17 Dec (run H) NEW data FINRA margin debt (finra_margin.xlsx, monthly 1997-2026, 1-month publication lag) (m3_margin_debt.md): trend rule
  (in market if debt > 12m avg) = classic trend filter: 1998-2011 Sharpe 0.58 vs 0.30, DD -16% vs -51%, but 2012-26 0.92 vs 1.01 (QQQ 0.87 vs
  1.07); froth rule and yoy regression ~0 (t -0.8..+0.2). FAIL (not above buy & hold in both halves). Context: Nov 2026 debt fell below its
  12m average (rule OUT) - fits the high-vol regime; no action.
- 17 Dec (run H) option D + margin-debt trend (m7_optd_margin.md): cutting the Nasdaq part when debt < 12m avg makes option D WORSE in both
  halves (Sharpe 0.97/0.85 -> 0.90/0.73 at x0.5, 0.85/0.60 at x0), DD unchanged (vol sizing already does the job). FAIL; option D unchanged.
- 17 Dec (run H) FINRA leverage ratio (debit / free credits; credits only from 2010) -> next 3m (m3_margin_ratio.md): right sign (high leverage
  -> weaker) but t -0.7/-1.4 in 2015-26 and only 8 quarters before. FAIL/too short. Now z +1.9 (high leverage) = context only.
- 17 Dec (run H) credit spread BAA-10y (FRED BAA10Y daily 1986+, 1-day lag) (m3_credit_spread.md): 'out when spread +30 bp in 21d' = no gain
  (SPY 0.67->0.57 / 0.60->0.65, QQQ ~same); MRD on widening days beyond VIX t -0.8 / +1.5 (sign flips). FAIL. (FRED HY OAS only 3 yrs now;
  NY Fed CMDI blocked by a bot page.)
- 17 Dec (run H) Cboe daily volumes 2019-26 (cboe_daily_volumes.csv; m3_call_euphoria.md): equity call-volume / call-put frenzy -> weaker QQQ
  20d only in 2023-26 (t -2.6/-2.3; 2020-22 +0.6/+0.4); ETP put/call high -> stronger QQQ 20d only in 2023-26 (t +3.2, 2020-22 -0.5). Both
  recent-only -> FAIL by rule; WATCH ETP put/call (hedging spike = buy) for 2027 data.
- 17 Dec (run H) watch_shadow.etp_pc_line (+test): nightly scorecard logs ETF-option put/call spikes (z>1) and QQQ next 20d from 14 Dec 2026; fetches missing Cboe days into cboe_daily_volumes.csv.
- 17 Dec (run H) MRD per leg (m1_mrd_legs.md): SMH ~43-45% of MRD P&L in every era (not a recent concentration), all 3 legs positive in
  2023-26 (leg Sharpe QQQ 1.34, SMH 1.09, XLK 1.02); leg correlation rising (0.55-0.7 -> 0.78-0.85 in 2022-26) = less diversification inside MRD. No change.
- 17 Dec (run I) NEW data: Cboe option-strategy benchmark indices (data_cboe_strat/: PUT, BXM, BXMD, BXN, CNDR, PPUT, WPUT, CLL; cdn.cboe.com
  daily_prices/<IDX>_History.csv, follow redirect) (m7_cboe_optstrat.md): is a covered-call / put-write income product a better IBKR holding?
  Alpha vs S&P TR 2007-16 / 2017-26: PUT +1.4 (t 0.7) / -0.1, BXM -0.4 / -1.2, BXMD +0.3 / -0.8, WPUT +1.3 / -4.3 (t -2.5); BXN vs QQQ -1.9 / -1.0;
  Sharpe 2017-26 PUT 0.84, BXM 0.72, BXN 0.79 vs S&P 0.96 / QQQ 1.03 (before ~0.35-0.6% ETF fees). Only less drawdown, same as holding less
  stock. FAIL; option D unchanged. Closed.
- 17 Dec (run I) NEW data FRED NFCI / ICSA (jobless claims) / T10Y3M, month-end in/out with 7-day lag, 0.14%/switch (m3_macro_timing.md):
  S&P Sharpe 1972-99 / 2000-26: B&H 0.39/0.44; NFCI<=0 0.51/0.50 (DD -17/-45 vs -44/-51) BUT NFCI is re-estimated with hindsight (look-ahead)
  and on QQQ it loses (0.89 vs 0.96 2013-26); claims 4w > 1.15x 52w low = out: 0.38/0.49, DD -30/-29 (halves DD), QQQ 0.20 vs -0.02 (2000-12)
  but 0.76 vs 0.96 (2013-26); curve < 0 = out: 0.70 (1983-99) / 0.34 vs 0.44. Inside option D (m7_optd_claims.md): claims rule 0.97->0.99 /
  0.85->0.78 (x0.5), DD same (vol sizing already does it). FAIL, option D unchanged. Now: all IN except NFCI trend (B).
- 17 Dec (run I) NEW data FRED WALCL/WTREGEN/RRPONTSYD 'net liquidity' (m3_net_liquidity.md): 4w change z -> next 4w QQQ t -1.95 (2003-14) vs
  +2.09 (2015-26), SPY -1.85 / +2.25 (sign FLIPS); weekly in/out on QQQ Sharpe 0.73/0.58 vs B&H 0.67/0.77. FAIL (the 2021-23 story is recent-only).
- 17 Dec (run I) commodity backwardation proxy (front fund vs 12-month fund 21d, m3_cmdty_carry.md): USO/USL/DBC when 'backwardated'
  Sharpe 0.03-0.29 in both 2008-16 and 2017-26 (t <= 0.9), UNG negative. Avoids the big crashes but no edge. FAIL, closed.
- 17 Dec (run I) BLOCKED: GDELT news-tone API (api.gdeltproject.org) - proxy closes the tunnel, 3 tries with 2 query forms; SEC EDGAR
  (efts full-text + full-index) 403. Do not retry GDELT/EDGAR from the cloud. Full CI suite local: 49/49 green.
- 17 Dec (run I) VXN/VIX ratio (Nasdaq-specific fear) -> QQQ minus SPY next 21d (m3_vxn_spread.md): beta -24 bp/z (t -1.1, 2002-13),
  -38 bp/z (t -2.1, 2014-26); quintile spread t 0.1 / -1.3. Wrong sign vs the risk-premium idea and weak early. FAIL, no QQQ tilt.
  auctions_30y.json re-checked against Treasury's tentative PDF: still 7 dates, last 2027-04-13 (stamp refreshed).
- 17 Dec (run I) MRD overnight vs next-day split (m1_mrd_overnight.md): gross %/yr overnight + day = 5.2 + 6.5 (2006-15), 11.0 + 14.6
  (2016-26), 16.4 + 8.1 (2023-26). Both halves of the bounce matter; 'exit at next open' (round trip every held night) Sharpe 0.03 / 0.59
  vs live 0.67 / 1.38. FAIL, keep the 15:50 exit. (Recent years lean overnight -> watch, no change.)
- 17 Dec (run I) US presidential cycle (m3_election_cycle.md, S&P price 1928-2025): year-3 (pre-election, = 2027) mean +11.8% (1928-75) /
  +16.2% (1976-2025) vs rest, t 1.07 / 1.73, up 19 of 24. Not significant (12 obs per half) -> context only (mild tailwind story for
  2027), no option-D tilt.
- 17 Dec (run I) macro shock days (oil spike/crash, dollar spike/drop, rate spike; 5d z > 2, de-clustered) -> next 20d QQQ/SPY/TLT/GLD
  (m3_macro_shocks.md): 0 of 20 cells t >= 2 same sign in both 2008-16 and 2017-26 (best: dollar spike -> QQQ -0.9/-1.5%, t -0.8/-1.0).
  FAIL, closed.
- 17 Dec (run I) bond 'hangover' on new-month days 1-3 (m3_bond_newmonth.md): TLT d1-3 -17 bp/day (t -3.5, 2003-05), -13 (t -3.0, 2006-15)
  but +1.0 (t +0.5, 2016-26); 30y yields 1986-05 flat. Gone in the recent decade while tme (last 3 days) stays t +2.6..4.1. FAIL, no short add-on.
- 17 Dec (run I) independent re-check of the core shadow's +2.48% (14-16 Dec, engine off): yfinance bars -> all 3 MRD legs IBS 0.00-0.01
  at the 14 Dec close (IBS path, below SMA200), held 15 Dec (IBS 0.01-0.02), exit 16 Dec (IBS ~0.8). Leg returns 15 Dec -0.96% avg,
  16 Dec +3.50% avg -> ~+2.5% at 1.0 gross. Shadow number CONFIRMED (no bug); the Needs-Felix line is accurate.
  Tried: gold post-holiday deeper check on pre-GLD history -> FRED London gold fix series removed (HTML page), no other free daily source; skipped.
- 17 Dec (run I) option D as Felix really holds it (EUR account, unhedged UCITS, XEON cash) (m7_optd_eur.md): live rule (signals from USD
  proxies) in EUR Sharpe 0.83 / 0.81, CAGR 11.7 / 9.6%, DD -14 / -16% (2008-15 / 2016-26); signals on EUR prices 0.79 / 0.79 -> keep USD
  signals (optd_ticket as is). Nasdaq B&H in EUR 0.69 / 0.83, DD -41 / -31%. In EUR, option D = about Nasdaq's Sharpe with half the drawdown.
- 17 Dec (run I) auct per year 2010-26 incl. Nov/Dec 2026 (m3_auct_recent.md, SPTL short day -5 -> auction day): mean +20 / +30 / +31 bp
  per window (2010-15 / 2016-21 / 2022-26, t 1.2 / 1.6 / 1.4), 2025-26 +23 bp (t 0.7); BUT median only -9 / +20 / +5 bp and hit rate ~50%:
  the edge lives in a few big windows (Nov 2026 +256, Dec 2026 -192 bp). Not fading; expect many small losers -> judge auct only on
  12+ months of windows (same logic as the tme review rule). No change.
- 17 Dec (run I) PEAD forward-test clock (m4_pead_review_clock.md): rule events 2022-26 ~19/yr pead, ~40/yr peadw-strong (before the 5-slot
  cap). 30 peadw trades take ~9+ months; sd of the 40d excess per trade 14% -> after 30 trades the 95% band of the mean is +-5 pp, so the
  pre-registered 'drop peadw if flat after ~30 trades' cannot tell +1%/trade from 0. => the PEAD paper test is an execution check only;
  keep/drop decisions must come from the point-in-time research (pead ~0..+1%/trade), not from 30 paper trades.
- 17 Dec (run I) tme per window 2010-26 (m3_tme_windows.md, VGLT day -4 close -> last day close): mean +40 / +39 / +19 bp per window
  (2010-15 / 2016-21 / 2022-26, t 2.9 / 3.0 / 1.2), median +36 / +36 / +23, hit 65% / 68% / 58%; 2026 -37 bp (hit 5/11). Unlike auct, tme
  wins in most windows (median > 0) -> a run of losing windows is more telling for tme than for auct. Consistent with the H3 review rule.
- 17 Dec (run I) MRD per trade (m1_mrd_trades.md; one leg's holding spell, after costs): ~150 leg-trades/yr (median 13/month), avg hold
  1.6 days; mean +0.17 / +0.50 / +0.36% per trade, median +0.30 / +0.49 / +0.47%, hit 60 / 69 / 64% (2006-15 / 2016-21 / 2022-26);
  avg win +1.2..1.6% vs avg loss -1.2..-1.8%, worst -12%. Paper yardstick: ~6 of 10 trades win; a month with hit < 50% is normal noise.
- 17 Dec (run I) ROT preview for the 31 Dec decision (126d momentum, 16 Dec closes): TLT -3.2%, IAU -13.7% -> both negative = CASH. To flip,
  TLT must close 31 Dec >= ~83.81 (+2.7% from 81.64); IAU would need +12.8% (no chance). Most likely ROT stays in cash for January;
  TLT is the only candidate. (The engine is off anyway until Felix re-enables it.)
- 17 Dec (run I) Treasury mid-month (15th) coupon settlement (m3_bond_settle15.md): no supply dip before settlement - if anything bonds
  were UP into refunding settlements in 2003-14 (TLT +13.6 bp/day t 1.8), nothing in 2015-26 (t -0.2) or on 30y yields 1986-2002 (t 1.3).
  FAIL, closed (the auction-day effect, not settlement, is where supply shows).
- NEXT (run I, 17 Dec ~06:50 Berlin): (1) a run between 15:00 and 21:50 Berlin today must run research/mission/pead_preopen_check.py and
  commit (ACN, CTAS, GIS, KMX); (2) tonight/tomorrow: python tools/bf_scorecard.py + commit (17 Dec close; core shadow, MRD watch);
  (3) new-data ideas left untried: none strong - daily ETF/macro space looks exhausted (run I: 13 more FAIL/context); priority stays on
  forward-record upkeep and M5 once Felix sets up Flex. Blocked from cloud: GDELT, SEC EDGAR, AAII, FRED London gold fix (removed).
- 17 Dec (run J) J1 FIX optd download: yfinance threaded download dropped SHY ('database is locked') -> optd_ticket crashed (IndexError),
  same path feeds the nightly scorecard's option D preview. New optd_shadow.download(): threads=False + 3 retries until every symbol
  has data; used by optd_shadow.report and optd_ticket.report; test added to tests/test_optd_ticket.py. Full suite 49/49 green.
  Ticket PREVIEW (16 Dec close, fractional): XNAS 18.4% (BUY 3.247 @ <=56.38), XEON 81.6% (BUY 5.372 @ <=151.57), bonds/gold 0
  -> option D is mostly in cash now (high Nasdaq vol, TLT/gold trends negative). Real decision = 31 Dec close.
- 17 Dec (run J) J2 multiple-testing haircut (m1_haircut.md, Bonferroni over M tests on the honest t's): tme pooled t ~4.1 clears even
  M=150 (haircut Sharpe 0.66); auct (t 2.4) and rot (t 2.4) pass only if counted as single literature tests; mrd (unseen t 2.06) is
  'plausible' only (one unseen test); pead ~0. Order of proof unchanged: tme > auct/rot > mrd > pead. No engine change.
- 17 Dec (run J) J3 half-day calendar check vs NYSE's official 2026-28 list (ICE press release): 2027 early close only Fri 26 Nov
  (24 Dec 2027 is a FULL holiday), 2028: 3 Jul + 24 Nov. Holiday lists in bf_scorecard/cfd_shadow match exactly. bf_live.yml: guard /
  hand-over / evening cases now include 2028-07-03 and 2028-11-24; added half-day start crons for 26 Nov, 3 Jul (16:35 UTC, summer)
  and 24 Nov (harmless early chain starts on normal weekdays). live_scorecard HALF_DAYS: 24 Dec 2027 removed (holiday). Engine itself
  takes half days from the Alpaca calendar (unchanged). yaml ok, early-close test green.
- 17 Dec (run J) J4 NEW data Korea exports (FRED XTEXVA01KRM664S, OECD SA; Korea releases on day 1 of next month) -> rest-of-month
  SMH/QQQ/SPY/EEM (m3_korea_exports.md): high yoy growth -> weaker next month (contrarian) t -1.8..-2.5 (2003-13, crisis-driven) but
  -0.8..-1.4 (2014-26); acceleration in/out rule below B&H in all 8 cells. FAIL. Context: Oct 2026 exports +60% yoy (z +1.4, AI chips).
- 17 Dec (run J) J5 NEW data daily Economic Policy Uncertainty (FRED USEPUINDXD) -> next 21d SPY/QQQ/TLT/GLD (m3_epu.md): no cell
  t >= 2, signs flip between 1994-2009 and 2010-26 (best GLD +1.8 recent only). FAIL. Now EPU z +1.25 (high) = context.
- 17 Dec (run J) J6 NEW data Kim-Wright 10y term premium (FRED THREEFYTP10) (m3_term_premium.md): level -> next-month TLT t +1.89 (2003-14)
  / +0.55 (2015-26), 1m change +-0.5; tme window high vs low term premium diff t +1.0 / -0.9 (level), +0.4 / +0.55 (change). FAIL,
  tme sizing stays flat. Now 0.85% (-0.07 in 1m).
- 17 Dec (run J) J7 yen carry-unwind shocks (USDJPY 5d z < -2, 63 events 2004-26) -> QQQ/SPY/SMH next 5/20d (m3_yen_carry.md): all
  |t| < 1, 20d excess slightly negative both halves (QQQ -1.0 / -0.55%). No overshoot to buy. FAIL.
- 17 Dec (run J) J8 NEW data Michigan consumer sentiment (FRED UMCSENT) contrarian -> S&P / QQQ next 3/6m (m3_umich.md): no cell t >= 2
  (best +1.33), low-sentiment quartile lags the rest in 6 of 8 cells. FAIL. Now 48 vs 5y median 61.5 (very low) = context only.
- 17 Dec (run J) J9 NEW data NY Fed Weekly Economic Index (FRED WEI, +7d lag) -> next 20d SPY/QQQ/TLT (m3_wei.md): 13w change ~0
  (|t| <= 1.1); level t -2.3/-2.7 for SPY/QQQ only in 2017-26 (Covid swing), ~0 in 2008-16. FAIL.
- 17 Dec (run J) J10 option D after high-vol month-ends (QQQ 21d vol > 30%, 26 finished cases 2007-2025, ~8 independent episodes)
  (m7_optd_highvol.md): next 12m option D +11.3% mean / -6.4% worst vs QQQ +25.3% / -47.3%; D beats QQQ only 23% (12m), 41% (3m).
  Being ~80% cash now is insurance with a big premium in rebound years (2009, 2020, 2025). Rule unchanged (frozen); info for Felix.
- 17 Dec (run J) J11 option D dial menu (m7_optd_target.md; first try had a NaN bug -> fixed with fillna, live row reproduces 9.3%/0.85):
  CAGR/Sharpe/DD 2005-15 | 2016-26: target 10% 8.1/0.86/-15 | 7.1/0.75/-17; LIVE 15% 9.6/0.94/-16 | 9.3/0.85/-18; 20% 10.4/0.95/-16 |
  10.2/0.87/-22; 25% 10.8/0.97/-17 | 11.0/0.89/-23; 70% Nasdaq share 15-25%: 9.1-10.9 | 10.6-12.8, DD to -29%. Sharpe flat 15-25% ->
  live 15% is robust; a higher target is a risk choice for Felix (+~1%/yr per +5 pts target), not an edge. Rule unchanged.
- 17 Dec (run J) J12 NEW data real-time Sahm rule (FRED SAHMREALTIME, first-release unemployment = no look-ahead) as S&P/QQQ out-switch
  (m3_sahm.md): Sharpe 1960-92 0.50 -> 0.23/0.24, 1993-2026 0.63 -> 0.75 (DD -53 -> -25%), QQQ 2000-12 0.07 -> 0.20-0.25 but 2013-26
  1.06 -> 0.88-0.91 (-4%/yr). Works only in 2001/2008. FAIL. Now -0.03 (no recession signal).
- 17 Dec (run J) J13 nightly-shadow robustness: new tools/yfdl.py (threads=False, retry until every symbol has Close data, raises
  after 3 tries) now used by core_shadow, cfd_shadow, basket_shadow and optd_shadow/optd_ticket (same dropped-symbol risk as J1).
  tests/test_yfdl.py added to tests.yml; full suite 50/50 green; live calls of all 4 shadows OK (core +2.48% since 14 Dec, optd +0.04%).
  The engine (bf_live, Alpaca data) is NOT touched.
- 17 Dec (run J) J14 TSMC monthly-revenue window (calendar days 8-12, release ~10th) on SMH / TSM / SMH-QQQ (m3_tsmc_revenue.md):
  all |t| < 1, signs flip 2005-15 vs 2016-26. FAIL.
- 17 Dec (run J) J15 tme in December (first paper window 28-31 Dec) (m3_tme_december.md): Dec windows hit 50% / 45% (TLT 2003-14 /
  2015-26), 47% (30y yield 1986-2002) vs 62-65% other months; mean +0.56 / -0.02% / -0.1 bp vs +0.38 / +0.31% / +3.0 bp; diff t +0.4 /
  -1.1 / -1.6. Not a skip rule (t < 2, would be data-mining), but the year-end window is ~coin flip: ignore its result in the review.
- 17 Dec (run J) J16 gold/silver and copper/gold ratio 63d change z -> next 21d QQQ/TLT/GLD (m3_gold_silver.md): gold/silver QQQ
  t -2.68 / +0.84, TLT +2.86 / +0.18 (2006-15 / 2016-26: 2008-only); copper/gold |t| <= 1.6, signs flip. FAIL.
- 17 Dec (run J) J17 bf_scorecard: benchmark (QQQ/SPY) and fill-vs-close downloads now via tools/yfdl (retries); pead_shadow left on
  plain yf.download on purpose (~350 names, sequential retries would take minutes and a delisted name would always 'miss').
  scorecard + ledger tests green; live bench() call OK (16 Dec QQQ 638.94).
- NEXT (run J, 17 Dec ~09:45 Berlin): (1) a run between 15:00 and 21:50 Berlin today: python research/mission/pead_preopen_check.py
  + commit (ACN, CTAS, GIS, KMX); (2) after the 17 Dec close: python tools/bf_scorecard.py + commit; (3) engine still OFF (all
  workflows disabled_manually except tests, API check 07:25 Berlin) -> Needs Felix unchanged; (4) research: run J added 9 more FAILs
  (Korea exports, EPU, term premium, yen, UMich, WEI, Sahm, TSMC window, metal ratios); only forward-record upkeep, M5 (Flex) and
  M7 option-D decisions (target dial, high-vol insurance cost: m7_optd_target.md, m7_optd_highvol.md) remain useful.
- 17 Dec (run K) K1 opening-gap reversal (buy gap-down open / short gap-up open, sell close; 0.10% round trip) on QQQ/SPY/SMH/XLK/IWM,
  gaps 0.5/1/1.5%/z>1 (m3_gap_reversal.md): 0 of 40 pass both halves; best t 1.79 (SMH down>1.5%, 2000-12), all t < 1.3 in 2013-26. FAIL.
- 17 Dec (run K) full local CI suite 50/50 green (test_kill_stale takes ~2 min locally, network timeouts; GitHub CI green 06:45 UTC).
  Workflows re-checked read-only via REST: all disabled_manually except 'Bot tests' -> Needs Felix unchanged.
- 17 Dec (run K) K2 FX month-end hedge flow (SPY-EFA month-to-date at day -4 -> FXE/UUP/EURUSD to last day, m3_fx_monthend.md):
  wrong sign (t -1.8 / -1.9 2006-15), ~0 in 2016-26 (|t| <= 0.6). FAIL.
- 17 Dec (run K) K3 year-end tax-loss reversal (S&P 500 point-in-time, bottom YTD decile on 18 Dec -> 10th trading day of Jan,
  m3_taxloss.md): losers - all +0.6% (t 0.6, 2005-14) / +1.3% (t 1.4, 2015-25), losers - winners ~0 (t -0.1). Mostly beta. FAIL.
- 17 Dec (run K) K4 stock momentum re-check on POINT-IN-TIME S&P 500 (m3_mom_pit.md; 12-1 / 6-1 top decile, monthly, 0.10%/side turnover)
  vs equal weight: 12-1 -1.6 / +3.0 %/yr (t -0.4 / 0.8, 2005-14 / 2015-26), DD -54%; 6-1 t -0.2 / 0.5; low-MAX t -0.8 / -2.3. FAIL (closed;
  the 12 Dec 'survivorship' doubt resolved: no edge).
- 17 Dec (run K) K5 2027 FOMC calendar check vs Fed releases (5 Sep 2025 original; 12 Nov 2026 REVISED): 2027 meetings Jan 27, Mar 17,
  Apr 28, Jun 9, Jul 28, Sep 15, Oct 27 (strategy meeting, NO policy decision announced), Nov 17 (no December meeting). watch_shadow
  fomc_safe list had Oct 27 as a decision day -> removed (7 decision days); test added in tests/test_watch_shadow.py. Green.
- 17 Dec (run K) K6 live-config universe health: all 354 symbols of live_tomorrow.json (mrd 3, pead 107, peadw 239, rot 2, tme 1, auct 2)
  have Yahoo closes up to 16 Dec 2026 - no delisted/renamed/acquired name. No change.
- 17 Dec (run K) K7 bf_live.yml summer-time coverage: from 14 Mar 2027 (US DST) all 20:xx UTC crons become 16:xx NY (guard stops them),
  leaving only 19:07-19:52 UTC (15:07-15:52 NY). Added cron "7,22,37,52 18 * * 1-5" (14:07-14:52 NY summer; 13:07-13:52 winter -> waits,
  hands over at 15:00 NY like any early start). Engine code untouched; yaml ok; early-close test green. Workflow still disabled (Felix).
- 17 Dec (run K) K8 crypto calendar (BTC/ETH day-of-week, weekend, turn of month; m3_crypto_calendar.md): 0 cells pass. BTC Monday
  (t 3.3) and BTC turn-of-month (+3.0%, t 3.5) only in 2015-20 (t 1.2 / 0.0 since 2021); ETH TOM +1.3 / +1.2% (t 1.8 / 1.3). FAIL.
- 17 Dec (run K) K9 DST-gap check of the M7 yield tickets: in the US-summer/EU-winter week (14-28 Mar 2027) the US close is 21:00 Berlin.
  yield_ticket prints Thu 25 Mar 20:50 for the March tme entry (Good Friday 26 Mar skipped correctly), 21:50 after 28 Mar; auct 6 -> 13 Apr.
  Correct, no change.
- 17 Dec (run K) K10 closed the OPEN 'Alpaca live for a German resident' (m7_alpaca_live_de.md): non-US individual live = invite-only
  beta, $30k minimum, wire only (Alpaca blog 2020); 2026 EEA passporting is for broker partners, not retail; US ETFs blocked for EU retail
  (no KID). Not a route at ~1k EUR -> no need to ask Alpaca support.
- 17 Dec (run K) K11 tests/test_workflow_crons.py (in tests.yml; CI now also runs on bf_live.yml changes): parses the bf_live.yml crons
  (UTC) and checks >= 4 starts 13:00-15:45 NY on winter, summer and US-summer/EU-winter weekdays plus a start before 12:40 NY on the 4
  half days. Now 15 (winter) / 7 (summer) starts; without K7's 18:xx slots summer had only 3 -> test would fail. Green.
- 17 Dec (run K) K12 FOOTGUN fixed: running a test by hand ('python tests/test_x.py' without BF_NOLOG, as run K did first) wrote fake
  engine lines into logs/bf_live/<today>.log -> bf_scorecard then showed '5 gross-cap trims' that never happened. Deleted the fake log;
  bf_live.log() now also skips file writes when the script runs from tests/ (_UNDER_TESTS; the engine runs as tools/bf_live.py, unaffected).
  Full suite via tools/run_tests.sh 51/51 green; scorecard re-run clean (16 Dec data). USE tools/run_tests.sh for the local suite.
- 17 Dec (run K) K13 M5 step 2: tools/ibkr_flex.py --optd [--preview] turns a Flex statement into the option D ticket from the REAL
  holdings (optd_args: picks option D lines, auto-detects fractional XNAS/IS04 vs whole LYMS/SXRC, cash from the Cash Report, lists
  other positions as 'left alone'). End-to-end on a synthetic statement (XNAS 3.247 + XEON 5.372, 16 Dec preview) -> 0 orders (on target).
  4 new checks in tests/test_ibkr_flex.py; green. Still waits for Felix's Flex email setup (Needs Felix).
- 17 Dec (run K) K14 watch_shadow + gld_posthol (frozen WATCH rule from m3_postholiday.md: long GLD close-to-close on the first trading
  day after a weekday closure; t 2.3 / 1.7): first trades Mon 28 Dec 2026 and Mon 4 Jan 2027, ~9-10/yr; shown nightly in the scorecard.
  Tests updated (5 rule lines, holiday detection); green. Gmail check: no IBKR Flex email yet (M5 still waits for Felix).
- 17 Dec (run K) K15 watch_shadow + tlt_buyback (frozen WATCH from m3_buyback.md, t 1.3): TLT close-to-close on Treasury long-end
  (10-30Y buckets) buyback operation days, dates live from fiscaldata buybacks_operations (reachable; schedule posted ahead, e.g.
  17 Dec 5-7Y op listed before it ran). None long-end since 14 Dec yet. report(bb=...) keeps tests offline; tests green.
  Decide on both new watch rules (gld_posthol, tlt_buyback) mid-2027 with ~10 / ~25 forward events.
- 17 Dec (run K) K16 scorecard hygiene: option D ticket showed 'nan' in the limit column for legs without an order -> now blank
  (optd_ticket.ticket). Scorecard scan: no other error/missing lines. Tests green.
- 17 Dec (run K) K17 BUG fixed in the option D whole-share ticket: bond leg was labelled SXRC but priced with IS04.DE. Yahoo 17 Dec:
  IS04.DE = iShares $ Treasury Bond 20+yr UCITS USD (Dist) ~2.88 EUR; SXRC (Munich/gettex) = same index, other share class ~4.22 EUR
  -> share count +47% too high and buy limit ~32% below market (order would never fill). Now IS04 (Xetra, fraction-eligible) in both
  maps; tests renamed; green. The IBKR plan doc still says SXRC for the bond leg -> use IS04 (noted in the log doc).
- 17 Dec (run K) K18 NEW data AQR TSMOM factors (monthly 1985-May 2026, aqr.com xlsx reachable; also Ken French library reachable):
  option D with a trend-fund leg (TSMOM at 10% vol, -1.5%/yr fee) instead of / next to the TLT/gold rotation (m7_optd_tsmom.md):
  Sharpe D_live 1.16 / 1.33, D_trend 1.24 / 1.18, D_mix 1.31 / 1.37 (2005-15 / 2016-26); trend alone 0.93 -> 0.21. Mix halves 2022
  loss but needs +0.10 in both halves -> FAIL, option D unchanged.
- 17 Dec (run K) CLOCK: always stamp log entries with `TZ=Europe/Berlin date` - runs J and K first wrote guessed times 1-3 h ahead (fixed
  for K in the doc: K1-K18 = 08:26-09:05 Berlin). pead_preopen_check run at 03:05 NY (before the releases): all 6 MISSING as expected;
  the real check still needs a run 15:00-21:50 Berlin today.
- 17 Dec (run K) K19 independent review (fresh agent) of today's diffs (bf_live log guard, bf_live.yml crons, optd_ticket IS04,
  ibkr_flex --optd, watch_shadow): no blocking bug; engine logging unaffected. Fixed its 3 findings: (1) ibkr_flex optd_args mixed
  holdings (whole LYMS next to fractional lines) -> 'FIRST: SELL LYMS', its value counted as cash (no double Nasdaq leg); (2) docstring;
  (3) gld_posthol now needs a KNOWN NYSE holiday in the gap (cfd_shadow.NYSE_HOL, runs to 2027 -> extend with 2028 holidays in 2027),
  a missing Yahoo row no longer makes a fake trade; tlt_buyback doc says the TIPS buckets are included (same as research). Tests green.
- 17 Dec (run K) K20 NYSE 2028 holidays added to cfd_shadow.NYSE_HOL and bf_scorecard.NYSE_HOLIDAYS (ICE release 23 Dec 2025: 17 Jan,
  21 Feb, 14 Apr, 29 May, 19 Jun, 4 Jul, 4 Sep, 23 Nov, 25 Dec; NO New Year holiday 2028 (1 Jan = Saturday)). gld_posthol and the CFD
  shadow now run correctly through 2028. Tests green.
- 17 Dec (run K) K21 fomc_safe list + 26 Jan 2028 (first 2028 meeting, same Fed release); rest of 2028 when the Fed posts it (~Aug 2027).
- 17 Dec (run K) K22 tests/test_calendars.py (in CI): official NYSE 2026-28 holidays/half days vs cfd_shadow, bf_scorecard, live_scorecard and the bf_live.yml half-day guard -> all in step; catches future drift between the copies.
- 17 Dec (run K) K23 scorecard re-run (16 Dec data) and committed: option D ticket now IS04 with blank limits, watch list shows gld_posthol + tlt_buyback.
- 17 Dec (run K) K24 quad-witching weeks (witching week / week after vs other weeks, SPY/QQQ/IWM, m3_quad_witching.md): all |t| <= 1.25, folklore 'week after is weak' only 2000-12. FAIL.
- NEXT (run K, 17 Dec 09:16 Berlin, real clock): (1) a run between 15:00 and 21:50 Berlin today: python research/mission/pead_preopen_check.py
  + commit (ACN, CTAS, GIS, KMX pre-open; MU, NKE after close); (2) after the 17 Dec close (~22:15 Berlin+): python tools/bf_scorecard.py
  + commit; (3) engine still OFF (all workflows disabled_manually except tests) -> Needs Felix unchanged; (4) local suite: bash
  tools/run_tests.sh (sets BF_NOLOG; 53 tests now incl. test_workflow_crons, test_calendars); (5) new data reachable: AQR data sets
  (aqr.com xlsx) and Ken French library; (6) IBKR plan doc still names SXRC for the bond leg -> tickets use IS04 (Felix: read the log).
- 17 Dec (run K) K25 BTC weekend move -> QQQ Monday open->close / Mon->Tue (m3_btc_weekend_qqq.md): all |t| <= 1.5. FAIL.
- 17 Dec (run K) K26 IBKR fee re-check (interactivebrokers.ie stocks-europe page, 17 Dec): Germany Tiered 0.05%, min 1.25 EUR, max 29 EUR (+ Xetra exchange/clearing on top) -> FEE 1.40 in optd_ticket still right; Fixed = min 3.00 EUR -> on Fixed pricing option D fees would be ~2x (~2.6%/yr at 1k EUR): Felix must be on Tiered (already in the plan doc). Fractional orders: same 1.25 EUR minimum.
- 17 Dec (run K) K27 option D timing luck (m7_optd_offset.md, decision day shifted -10..+10 trading days): Sharpe 0.71-1.00 / 0.71-0.85 (2006-15 / 2016-26), mean ~0.86 / ~0.78; month-end (k=0) is the best of 11 in 2016-26 -> honest yardstick Sharpe ~0.8, ~8-9%/yr, DD to ~-20% (was 0.85 / 9.3% / -18%). Rule unchanged.
- 17 Dec (run K) K28 ROT timing luck (m3_rot_offset.md): Sharpe by decision offset 0.46-0.72 (2006-15, k=0 0.67) / 0.41-0.51 (2016-26, k=0 0.47) -> not date-lucky recently; yardstick holds. No change.
- 17 Dec (run K) K29 auct window grid (m3_auct_offset.md, entry -8..-2 x exit -1..+1, TLT short): plateau, entries -8..-4 all positive both halves; live -5->0 +24 / +27 bp mid-plateau; entry at -3 or later ~0 (late catch-up adds little). No change.
- 17 Dec (run L) L1 NEW data Ken French factors: factor momentum (m3_factor_mom.md). TSFM 1m minus equal-weight factors +4.5%/yr t 5.1
  (1964-94) / +2.5% t 2.0 (1995-2026) / +1.1% t 0.6 (2015-26); long-only ETF version (MTUM/VLUE/QUAL/USMV/IWM/SIZE vs SPY, 2014-26)
  -1.7%/yr vs SPY (t -0.9). FAIL.
- 17 Dec (run L) L2 EUR investor FX hedge for option D's Nasdaq leg (m7_fx_hedge.md; FRED DEXUSEU + Euro 3m rate): always-hedged -3.3%/yr
  vs unhedged 2013-26 (Sharpe 0.95 vs 1.12); FX-momentum hedge +2.7%/yr t 1.3 (2000-12) but -1.2..-1.8%/yr (2013-26). FAIL -> keep XNAS unhedged.
- 17 Dec (run L) L3 option D rotation + broad commodities (DBC) as 3rd candidate (m7_optd_dbc.md): 2007-16 Sharpe 0.70 -> 0.67, DD -12 -> -23%;
  2017-26 0.78 -> 1.08 (+4.7%/yr t 2.1) but +1.6%/yr t 0.8 without 2021-22. FAIL (one-half, boom-driven), option D unchanged.
- 17 Dec (run L) checked optd_shadow: weights() includes a running-month preview row, but run() shifts weights by 1 day, so it never
  touches realized returns or the 'Current weights' line. No bug, no change.
- 17 Dec (run M) M1 Lunar New Year windows on Asia ETFs (EWH/EWT/EWS/EWY/FXI/EWM; 5 days before / after CNY, m3_lunar_newyear.md):
  pre-CNY positive in all 12 ETF x half cells, but 0 pass; pooled basket net +216 bp t 2.7 (2000-12) -> +47 bp t 0.7 (2013-26). Faded. FAIL.
- 17 Dec (run M) M2 option D ticket now names the ORDER DAY: first Xetra trading day after the month-end signal (tools/optd_ticket.py
  XETRA_HOL 2026-28 + 1 Jan 2029: 24/25/31 Dec, New Year, Good Fri, Easter Mon, 1 May). Dec 2026 month-end -> Mon 4 Jan 2027 (Xetra shut
  31 Dec + 1 Jan); Mar 2027 -> Tue 30 Mar. 4 checks in tests/test_optd_ticket.py; green. Extend XETRA_HOL for 2029 in 2028.
- 17 Dec (run M) M3 weekly short-term reversal on POINT-IN-TIME S&P 500 (bottom decile of last week, raw / GICS-sector-relative, vs EW;
  0.10%/side turnover; m3_reversal_pit.md): gross +21 / +19 %/yr (t 3.8) 2005-14 -> +5.4 / +5.5 %/yr (t 1.4 / 1.8) 2015-26; NET
  +12 / +10 (t 2.2 / 2.0) -> -3.6 / -3.5 %/yr. Costs (~9%/yr turnover) eat what is left. FAIL, closed. (PIT closes: /tmp/taxloss_close.pkl
  rebuilt with the m3_taxloss.py download, 841 symbols, ~3 min.)
- 17 Dec (run M) M4 low-turnover stock anomalies on POINT-IN-TIME S&P 500 (monthly, decile vs EW, 0.10%/side; m3_lowturn_pit.md):
  long-term reversal (36-12m losers) +3.1 / -0.8 %/yr (t 0.75 / -0.24; first half = 2008-14), 1-month reversal -0.3 / +0.2 (t ~0),
  'frog in the pan' smooth momentum -4.6 / -1.0 (t -1.3 / -0.3). All FAIL. Stock-level price anomalies in large caps: closed.
- 17 Dec (run M) M5 option D top-ups: optd_ticket.ticket now turns free cash >= 150 EUR (MIN_ADD; fee 1.40 = <1%) into ONE buy of the most
  under-weight leg when no leg breaks the 10-pt band (before: new money sat idle until a band break). Use: optd_ticket.py --held ... --cash 200
  (or ibkr_flex --optd, which passes the Cash Report). 3 checks in tests/test_optd_ticket.py; ibkr_flex tests green.
- 17 Dec (run M) M6 option D PREVIEW (nightly scorecard) now prints the exact dates: 'coming decision Thu 31 Dec US close -> place on Xetra
  Mon 04 Jan 2027' (optd_ticket.month_end_day = last NYSE day of the month via cfd_shadow.NYSE_HOL). 3 checks added; green.
- 17 Dec (run M) M7 NEW data ECB decision dates 1999-2026 (ecb.europa.eu mopo include pages, research/mission/ecb_dates_fetch.py ->
  ecb_dates.csv; ECB data API data-api.ecb.europa.eu also reachable). ECB-day drift (m3_ecb_day.md): day -1 positive in all 8 cells
  (Euro Stoxx/DAX/EZU, 2002-13 / 2014-26) but t 0.6-1.6; pooled 2002-26 +18 bp vs +4 (t 1.4-1.7); day 0 negative (t -0.2..-1.8).
  0 cells pass. FAIL (weak watch only; not added).
- 17 Dec (run M) M8 option D ticket: stale-price guard (optd_ticket.stale_warning): Yahoo EUR quotes are forward-filled, so a twin with no real
  price for > 4 calendar days now prints 'WARNING stale EUR price: ... check the live quote in IBKR'. 2 checks; green. (Seen 17 Dec intraday:
  IS04.DE 2.786 vs 2.883 the day before, -3.4% -> check for a distribution / bad tick before the 4 Jan order.)
- 17 Dec (run M) M9 IS04 -3.4% on 17 Dec explained: semiannual distribution ex-date (Yahoo IS04.DE dividends: 11 Dec 2025 0.0625,
  18 Jun 2026 0.0652; Dec ex-date ~0.065 = ~2.3%) + TLT -0.85% on 16 Dec. Not a bad tick. IS04 is the Dist class -> distributions
  land as EUR cash (~4.5%/yr of the bond leg); option D research uses TLT total return, so reinvest them: the M5 top-up rule does it once
  free cash >= 150 EUR, below that the cash just waits (at 1k EUR and 0-50% bond weight: <= ~25 EUR/yr, negligible).
- 17 Dec (run M) M10 NEW data ECB AAA euro govt yield curve (data-api.ecb.europa.eu YC, daily 2004+, saved ecb_yc_aaa.csv; m3_ecb_yc_monthend.md):
  last-3-day yield change (tme mechanism) 10y -0.44 vs -0.08 bp/day (t -1.7, 2004-14) / -0.27 vs +0.14 (t -2.0, 2015-26); 30y -0.94 vs 0.00
  (t -3.8) / -0.23 vs +0.12 (t -1.6) -> month-end extension flow CONFIRMED in euro bonds too (supports tme), weaker since 2015 like the US.
  ECB day -1 / day 0 in yields: |t| <= 1.9, signs flip. Research only (no euro long-bond route at 1k EUR).
- 17 Dec (run M) M11 NEW data ECB CISS systemic-stress index (daily, EA 1980+ and US; saved ecb_ciss.csv; m3_ciss.md). Switch out when
  CISS > trailing-3y 80th pct and rising (1-day lag, ~12-15% of days out): EA CISS on EZU Sharpe +0.03 / +0.18, on SPY +0.06 / +0.18
  (2001-13 / 2014-26; DD 2014-26 -34 -> -19%); US CISS on SPY +0.06 / +0.02, QQQ -0.02 / -0.06. Needs +0.10 in both halves -> FAIL.
  (EA CISS helped mainly in 2020/2022; same family as NFCI / credit spread / Sahm, all FAIL.)
- 17 Dec (run M) M12 tme size tilt for refunding months (Feb/May/Aug/Nov, biggest index extension; m3_tme_refunding.md): TLT window +0.49 vs
  +0.35% (t 0.6, 2003-14), +0.37 vs +0.25% (t 0.6, 2015-26), 30y yield 1986-2002 +1.7 vs +3.3 bp (t -1.1, sign flips). No tilt; tme stays flat 50%.
- 17 Dec (run M) SEC EDGAR XBRL frames (fundamentals, e.g. gross profitability on PIT S&P 500) need a declared contact User-Agent;
  not using an invented identity -> path parked (would need Felix's OK for a contact string). Not a blocker.
- 17 Dec (run M) M13 option D equity leg swap (m7_optd_equity_leg.md; same frozen rule, live row reproduces 9.6/0.94 | 9.3/0.85):
  CAGR/Sharpe/DD 2005-15 | 2016-26: QQQ 9.6/0.94/-16 | 9.3/0.85/-18; SPY 8.5/0.87/-14 | 7.9/0.81/-16; 50/50 9.0/0.91/-15 | 8.8/0.85/-17;
  ACWI (2008-15) 3.5/0.40 | 6.7/0.67. Nasdaq leg best in both halves (vol targeting tames its extra risk) -> keep XNAS. No change.
- 17 Dec (run M) M14 option D bond candidate (m7_optd_bond_leg.md): Sharpe 2005-15 | 2016-26: TLT 0.94 | 0.85 (live), IEF 0.84 | 0.91,
  TLH (2007+) 0.85 | 0.87. No candidate wins both halves -> keep TLT/IS04. (2022 about the same for all: -15%.)
- 17 Dec (run M) M15 option D vol lookback (m7_optd_vollb.md): Sharpe 2005-15 | 2016-26: 10d 0.92 | 0.86, 21d (live) 0.94 | 0.85, 42d 0.95 | 0.79,
  63d 0.95 | 0.80, EWMA 0.91 | 0.82. Flat plateau 0.79-0.95; live 21d robust. No change.
- 17 Dec (run M) M16 MRD entries by ECB CISS stress (m3_mrd_ciss.md): next-day return when yesterday's CISS > its 1y median vs below:
  higher in 12/12 cells (QQQ/SMH/XLK x US/EA CISS x 2000-12/2013-26), e.g. QQQ +31 vs +9 bp / +32-34 vs +15 bp; t 0.6-2.2 (EA CISS
  2013-26 all >= 2.0, 2000-12 <= 1.8). Same message as VVIX/COR1M: dips pay more in stressed markets (partly just bigger moves = more risk).
  WATCH (third independent confirmation), no sizing rule: a stress size-up would raise risk exactly in crashes; re-judge with forward data.
- 17 Dec (run M) M17 deeper check of M16, RISK-ADJUSTED (next-day return / trailing 21d vol; m3_mrd_ciss_riskadj.md): high-stress edge
  shrinks to t -0.1..1.5 (11/12 still positive). So the stress effect is mostly bigger moves, not a better edge per unit risk ->
  MRD equal sizing stays; the VVIX/COR1M/CISS 'watch' is downgraded to 'explained by vol'.
- 17 Dec (run M) M18 scorecard re-run (16 Dec data, ~6 min locally) and committed: option D previews now show 'decision Thu 31 Dec -> Xetra
  Mon 04 Jan 2027'; core shadow +2.48% since 14 Dec (QQQ +1.13%), now cash; engine missed 14-16 Dec (workflow off).
- 17 Dec (run M) M19 independent review (fresh agent) of today's optd_ticket changes -> 4 findings, all fixed: top-up now capped at the leg's
  gap (before: all cash into one leg could overshoot its target by ~26 pts -> forced sell next month), sized at the LIMIT price so cost +
  fee <= cash, price-0 legs skipped (was ZeroDivisionError), stale check counts Xetra trading days (> 2) instead of calendar days (no false
  alarm after Christmas/Easter). Holiday dates confirmed. 5 new checks; tests green.
- 17 Dec (run M) M20 option D's core idea re-checked on NEVER-USED data (Ken French daily market, US 1927-98, Europe/Japan/AsiaPac 1990-2026;
  data_kf/; m7_volmanage_intl.md): monthly min(1, target/21d vol) vs buy & hold: max DD smaller in 16/16 blocks (e.g. Europe 2008-26 -61 ->
  -44% at 15%, -34% at 10%), but Sharpe higher only in 3-4 of 8 (US 1927-62, Europe/AsiaPac 1990-2007; lower since 2008 everywhere).
  -> Vol management = drawdown cutter at a return cost, NOT a Sharpe booster. Option D's Sharpe comes from the TLT/gold rotation + Nasdaq;
  its vol leg is insurance. Expectation unchanged (yardstick ~0.8 Sharpe), rule unchanged.
- 17 Dec (run M) M21 tests/test_calendars.py (CI): + Xetra closures list vs optd_ticket.XETRA_HOL, + tripwire that fails CI from 1 Jul 2028 so a
  worker extends all calendar copies (NYSE/half days/Xetra/fomc_safe) for 2029 in time. Green.
- 17 Dec (run M) M22 MRD's RSI path on NEVER-USED US market history (Ken French daily 1927-98; m1_rsi2_1927.md): next-day excess after
  RSI2<20 & >SMA200: 1927-46 -3 vs +3 bp (t -1.0), 1947-72 -6 vs +5 (t -4.7), 1973-98 -13 vs +5 (t -5.6); 1999-2026 +11 vs +2 (t +2.4).
  Lag-1 autocorr +0.07 / +0.19 / +0.16 vs -0.08 since 1999. Dip-buying LOST money for 50 years when daily returns trended -> MRD is a
  regime bet on negative autocorrelation. The scorecard's mrd_autocorr alarm (> +0.10) is the key guard; it stays. No rule change, but
  real-money MRD (CFD route) must keep that alarm as a hard stop.
- 17 Dec (run M) M23 does the autocorr alarm protect on never-used history? (m1_rsi2_1927.md part 2, trailing 252d autocorr at the close):
  'trade only if < +0.10' kept 347/163/242 of 650/861/934 signals 1927-46/47-72/73-98, still -47% / -3% / -21% summed (t -2.0/-1.1/-2.3);
  'only if < 0' kept 67/33/34, ~flat (+3/-0.3/-1.5%), and 599 of 855 since 1999 (+77% vs +97% summed). So the +0.10 alarm is late; 0..+0.10 is
  already a danger zone. Not an engine gate (on QQQ 2016-26 a gate cut Sharpe 1.14 -> 0.86), but the scorecard text for 0..+0.10 now says
  so, and a real-money MRD (CFD route) should require autocorr < 0. Scorecard test green.
- 17 Dec (run M) M24 MRD RSI path on NEVER-USED intl markets (KF daily USD, 1991-2026; m1_rsi2_intl.md): works where the market's daily
  autocorr is negative (Japan 2008-26: +26 bp next day, t 4.0, autocorr -0.14), fails where positive (Asia-Pac ex Japan both halves:
  -9/-10 bp, t -3.1/-3.4, autocorr +0.12/+0.13), Europe ~0 (autocorr ~+0.02). Within-market split by trailing autocorr is noisy (Europe
  flips). Confirms M22: MRD = bet on a mean-reverting market; the edge is not universal. No rule change; keep the alarm, expect MRD only in
  negative-autocorr regimes (QQQ now -0.10).
- 17 Dec (run M) M25 MRD RSI path on 49 US industries (KF daily VW 1927-2026, 146k signals; m3_mrd_industry_ac.md; 21 MB file not committed):
  next-day excess (day-clustered) 1927-62 +2.5 bp (t 1.5), 1963-98 -13.7 (t -11.4), 1999-2026 -4.3 (t -2.3). Own-autocorr gate (< 0) helps
  only in 1927-62 (+9.8 vs -4.6), not since 1963 (-9.8 / -4.7). So dip-buying is NOT a general industry effect even since 1999; it lives in
  broad / tech indexes (QQQ, SMH, XLK, SPY). 'Sector-ETF MRD with autocorr gate' idea: dead before a full test. Live MRD unchanged.
- 17 Dec (run M) M26 MRD on EWJ / Asia country ETFs (follow-up of M24; m3_mrd_japan.md, m3_mrd_japan_wide.md): EWJ Sharpe 1.19 / 1.04 / 0.65
  (2000-07 / 2008-15 / 2016-26, 0.03%/side; 0.45 at 0.05%); pre-registered Asia basket (EWJ EWA EWH EWS EWT EWY) 2.61 / 0.98 / 0.77 (t 2.6),
  0.57 at 0.05%/side; per year +40%/yr 2001-03 -> ~+5%/yr since 2011 = the old 'stale Asian NAV' effect, mostly arbitraged away. Corr to live
  MRD 0.69; adding 0.5x to the live MRD book: Sharpe 0.26->0.83 (2000-07) but 1.37->1.30 (2016-26). FAIL (recent < 0.8 and hurts the book).
- 17 Dec (run M) M27 live MRD decay check (m1_mrd_decay.md; QQQ/SMH/XLK, per-year alpha vs beta x QQQ): mean alpha +6.7 / +4.0 / +14.7 / +12.7
  %/yr (2001-07 / 2008-15 / 2016-20 / 2021-26), alpha > 0 in 3/7, 5/8, 4/5, 5/6 years; 2025 +14.9, 2026 +17.7 (t ~1.1 each). No decay
  (unlike the Asia ETFs); 2016-26 is the brute-force fit period, so expect less, but no fading signal. Beta rising (0.43 -> 0.64 in 2025-26).
- NEXT (run M, 17 Dec ~11:05 Berlin, real clock): (1) a run 15:00-21:50 Berlin today: python research/mission/pead_preopen_check.py + commit;
  (2) after the 17 Dec close (~22:15 Berlin+): python tools/bf_scorecard.py (~6 min) + commit; (3) engine still OFF -> Needs Felix unchanged;
  (4) new reachable data this run: ECB data API (yield curves, CISS), ECB decision dates (ecb_dates.csv), Ken French international + 49
  industry daily (data_kf/, industries in /tmp only); SEC EDGAR needs a declared contact UA (parked). (5) Option D ticket: order day, top-up,
  stale guard all live in tools/optd_ticket.py (review-fixed). (6) MRD lesson: regime bet on negative daily autocorrelation (M22-M25).
- 17 Dec (run M) M28 MRD autocorr SIZE rule (1 if QQQ 252d autocorr < 0, 0.5 if 0..+0.10, 0 above; m1_mrd_acscale.md): Sharpe 0.42 -> 0.42 /
  0.70 -> 0.63 / 1.37 -> 1.30 (2001-07 / 2008-15 / 2016-26; DD 2001-07 -34 -> -21%); on the US market 1927-98 RSI path losses -39% -> -21%
  and -153% -> -13%. Pre-registered adoption needed a Sharpe loss <= 0.05 -> NOT adopted on paper (cost 0.07). Strong case as real-money
  insurance (CFD route): costs ~0.07 Sharpe in good regimes, removes most losses in trending ones. Felix decides if MRD ever goes real.
- 17 Dec (run M) M29 dip effect by size/value (KF 6 portfolios daily, m1_rsi2_size.md): since 1999 ONLY big growth (BIG LoBM) pays
  (+8.8 bp next day, t 2.3); big value -2.3 (t -0.6), mid -1.5, small growth -7.1 (t -1.3), small value -3.4. Before 1999 all lose
  (t -1.4..-13.7; autocorr +0.06..+0.35). So MRD = a big-growth (Nasdaq-type) effect, matching QQQ/SMH/XLK; the mega-cap basket route
  (M7) is consistent; no small/value variants worth testing.
- 17 Dec (run M) M30 test speed: tests/test_kill_stale.py took 2+ min (claude_bot's mover scan downloaded ~300 symbols from yfinance inside the
  test; result was always 0 for the fake date). Stubbed mover_scan.fetch_yf in the test -> 0.7 s, ALL PASS. Every other test < 8 s except
  test_auct (19 s). Local suite now well under 2 min. claude_bot.py itself untouched.
- 17 Dec (run M) M31 CFD shadow (M7 real-money candidate) now also tracks 'MRD autocorr-insured' (cfd_shadow.ac_scale: x1 / x0.5 / x0 for
  QQQ 252d autocorr < 0 / 0..+0.10 / > +0.10; legs(insured=True)); nightly line shows its P&L and today's scale (x1.0 now, autocorr -0.10).
  Builds the forward record of the version that would go real. 4 checks in tests/test_cfd_shadow.py; scorecard test green.
- 17 Dec (run M) M32 MRD IBS path on NEVER-USED S&P 500 history (^GSPC real high/low 1962+; m1_ibs_1962.md): next day after IBS < 0.3:
  1962-80 -28 vs +7 bp (t -9.0; old H/L data are rough, only 698 signals), 1981-98 -1 vs +8 (t -2.6), 1999-2026 +13 vs -1 (t +3.9);
  autocorr +0.22 / +0.04 / -0.10. Both MRD paths (IBS and RSI) are post-1999 phenomena -> same regime lesson (M22); keep the alarm.
- 17 Dec (run M) M33 option D worst case in never-seen history (stock half only, rest T-bills; KF US 1927-98; m7_optd_1929.md): max DD
  -40% (1929-32; static 50% stocks -57%), worst 12 months -22% (static -39%); 1946-72 -17%, 1973-98 -19%; CAGR ~0.3%/yr below static.
  So in a 1929-type crash option D could lose ~40% even with vol targeting (the rotation half, untestable before 1975, may cushion).
  Felix's 1k EUR: plan for a possible -40% (-400 EUR) in an extreme crash; typical bad case -15..-20%. Rule unchanged.
- 17 Dec (run N) N1 muni calendar (MUB/TFI/HYD/SHM/VTEB 2008-26, m3_muni_calendar.md): last-3 / first-3 / mid-month / Jun-Aug windows.
  FAIL: best MUB sleeve Sharpe 0.56 (Jun-Aug 2016-26); first-3-days up since 2016 in all munis (t 1.9-3.2) but not 2008-15, sleeves < 0.5
  after 0.03%/side. Watch only.
- 17 Dec (run N) N2 NEW DATA: CEF discount mean reversion (76 CEFs, Yahoo NAV tickers X<sym>X, 2005-26; m3_cef_discount.md, m3_cef_robust.md).
  Weekly: long the 20% cheapest by 252d discount z (signal lag 1 day), edge vs EW CEFs Sharpe 1.43 / 0.96, t 4.5 / 3.2 (2006-15 / 2016-26)
  at 0.10%/side; robust to weekday/lookback/share. Red flags: 0.20%/side -> 2016-26 0.32; lag 2 -> 0.94/0.39 (reversal part). Monthly FAIL.
  Long-only beta 0.5-0.7, DD -50%. Next: liquid-only + spread estimate before any paper sleeve.
- 17 Dec (run N) N3 CEF sleeve with fund-level costs (Abdi-Ranaldo spread, m3_cef_liquid.md): est. full spread ~0.55%; edge after costs
  Sharpe -0.65 / -0.96 (2006-15 / 2016-26); liquid half worse. FAIL = bid-ask bounce in illiquid funds. CEF line closed.
- 17 Dec (run N) N4 aggregate CEF discount as sentiment (m3_cef_sentiment.md): month slope flips sign (SPY t +2.7 in 2006-15, -1.2 in
  2016-26); MRD dip days no split in 2006-15. FAIL.
- 17 Dec (run N) N5 NEW DATA Nasdaq IPO calendar (ipo_priced.csv, 5,039 priced deals 2008-26) -> IPO lock-up expiry (m3_ipo_lockup.md):
  841 clean events; day -5..0 vs IWM -0.90% / -0.12% / +0.23% (2010-17 / 2018-26 / 2021-26), t ~0. FAIL. Post-hoc watch: run-up names
  -1.3% / -1.9%. SEC EDGAR still blocked: data.sec.gov refuses a non-personal UA ('undeclared automated tool') -> stays parked.
- 17 Dec (run N) N6 IPO long-run short (m3_ipo_longrun.md): surviving 6-36-month-old IPOs beat IWM ~+5%/yr -> short -8%/yr. FAIL
  (survivorship too big to test cleanly). IPO data line closed.
- 17 Dec (run N) N7 NEW DATA US macro surprises (Nasdaq economic calendar, econ_us.csv, 17.8k US rows 2010-26; m3_macro_surprise.md):
  1,157 usable releases (NFP mostly missing). Reaction right sign (t ~2), drift after the close none (d+1 slight reversal t -1); 30-day
  surprise index flips sign. FAIL. Fetch tip: api.nasdaq.com answers in ~10 s per call -> use timeout >= 45 s and 30-40 threads.
- 17 Dec (run N) N8 NEW DATA Nasdaq earnings history (149k releases 2010-26, EPS/consensus/% surprise) -> broad SUE drift without the gap
  rule (m3_sue_broad.md): 44k liquid events; BEAT 60d excess -0.3% / -0.1%, BEAT-MISS t -0.05 / 0.9 (2011-18 / 2019-26). FAIL.
  Possible later use: point-in-time EPS surprises for the PEAD universe (yfinance-free) -> earn_fetch.py.
- 17 Dec (run N) N9 PAPER ENGINE CHANGE: live PEAD rule re-tested on independent Nasdaq surprises (m3_pead_broad.md, causal close-to-close
  proxy, 7.5k events): live list +0.84%/trade (t 2.0) 2011-18 -> -0.07% (t -0.8) 2019-26. Weak events on the live list -1.32%/trade since
  2019 (t -3.6), strong +0.70%. -> pead w_weak 0.05 -> 0 (strong only, like peadw). Tests updated (smoke, pead_shadow, pead_refresh use
  strong events; test_pead_wide asserts w_weak 0). Suite 52/52 green. Pushed 08:40 NY (engine workflow still OFF anyway).
- 17 Dec (run N) N10 CORRECTION of N9 + peadw check (m3_peadw_broad.md): N9's 'live list' included peadw names. pead names only: weak -0.60%
  /trade since 2019 (t -0.9), strong +1.67%; peadw weak -1.64% (t -4.2, not traded anyway). w_weak 0 kept (weak <= 0 both lists), note +
  test text fixed. peadw strong ~0 since 2019 (+0.26%, t 0.1) -> existing drop rule fits. Edge left = moves >= 10% (+1.7% since 2019, t 0.6).
- 17 Dec (run N) N11 pead_preopen_check.py now also logs the Nasdaq earnings calendar (eps, consensus, surprise) next to Yahoo's surprise.
  First comparison (LEN, 16 Dec after close): Yahoo surprise -44.9% vs Nasdaq eps $2.03 vs $1.44 consensus (= +41%, surprise field N/A yet).
  Sources can disagree in SIGN (GAAP vs adjusted EPS?) -> do NOT add Nasdaq as an engine fallback until the check log shows how often they
  agree; ~2 weeks of checks in the Jan season. Run it 09:00-15:50 NY on report days.
- 17 Dec (run N) N12 Yahoo vs Nasdaq surprise agreement on the 107 pead names (pead_source_agree.md): 4,815 matched releases 2014-26, sign
  agrees 94%, strong class 93%, corr 0.38 (Nasdaq often GAAP EPS). Keep Yahoo (adjusted EPS) in the engine; Nasdaq = cross-check only.
- 17 Dec (run N) N13 aggregate earnings surprise (trailing 63d, Nasdaq data) -> next-month SPY/QQQ (m3_agg_surprise.md): |t| <= 1.5,
  mean-surprise slope flips sign. FAIL.
- 17 Dec (run N) N14 early IPO drift (buy day 1 or 5 close, hold 20d vs IWM, m3_ipo_early.md): means +1..+7% from outliers, medians
  ~-1%, t <= 1.5. FAIL.
- 17 Dec (run N) N15 energy inventory surprises (Nasdaq calendar; crude -> USO, gas storage -> UNG; m3_energy_surprise.md): no same-day
  reaction (t ~0) = data doubt; no drift. FAIL. Nasdaq econ calendar = weak source for weekly series.
- 17 Dec (run N) N16 REVERT N9 (pead_yahoo_groups.md): engine's own data (Yahoo + real opens) shows pead-name weak events +1.70%/trade
  since 2019 (t 1.0), +0.65% 2014-18 -> the Nasdaq proxy result does not hold; w_weak back to 0.05, test line removed (other test edits
  kept: they use strong events and pass either way). Suite 52/52. Lesson: re-test with the engine's own data before changing a rule.
  peadw weak -1.8% (t -1.8, not traded); peadw strong ~0 since 2019. Gap >= 10% leads on pead names (+5..+8%/trade, t ~1.7, small n).
- 17 Dec (run N) N17 PEAD groups on the long research files 2004-26 (pead_gap10_long.md): gap >= 10% best on pead names every period
  (+5.4/+7.8/+5.4%, t 2.7/2.5/1.7), not on unseen peadw names; weak positive on pead names, negative on peadw since 2013. Tilt kept.
- 17 Dec (run N) N18 PEAD release-timing cross-check Yahoo vs Nasdaq, 17 Dec - 5 Feb (pead_timing_check.py/.md): 197 names, 136 same date;
  all mismatches are unconfirmed late-Jan/Feb dates, none before 5 Jan. OPEN: re-run ~12 Jan 2027 (confirmed dates, session check).
- 17 Dec (run N) N19 surprise drift by analyst coverage (m3_sue_coverage.md): beat-minus-miss t <= 1.5 in every coverage group;
  PEAD-like 'beat + up 5%' negative in low/mid coverage since 2019. FAIL.
- 17 Dec (run N) N20 earnings big-move drift broad (m3_bigmove_broad.md): moves >= 10% drift in the pead/peadw large caps (+2.4..2.9%/40d)
  but not in the other ~2,000 liquid names since 2019 (-0.7%, median -2.2%). No widening; big-gap lean confirmed.
- 17 Dec (run N) N21 NEW DATA Fed H.8 bank Treasury holdings (FRED TASACBW027SBOG) -> TLT (m3_bank_bonds.md): 2004-14 t 2.7 (4w change,
  next month, revised data), 2015-26 nothing; switch below buy-and-hold. FAIL.
- 17 Dec (run N) N22 foreign official custody holdings (H.4.1) -> TLT: FRED request for WMTSECL1 hangs (3 tries, other FRED ids fine;
  likely wrong id) -> not tested, parked. Idea stays open (series id needed).
- 17 Dec (run N) N23 PEAD groups on later-removed S&P names (pead_removed_groups.md): all groups lose since 2013, weak worst every period
  (-2.8 / -16.2%, small n). Ordering supports the existing 5% weak tilt. No change.
- 17 Dec (run N) N24 UNG report-day WATCH re-check (m3_ung_report_day.md): plain Thursday -21/-31 bp (t -1.1/-1.7), short Sharpe
  0.37-0.52 < 0.8; calendar report dates show nothing (data doubt). Stays WATCH.
- 17 Dec (run N) N25 tme in Treasury-futures roll months (Feb/May/Aug/Nov; m3_tme_roll.md): +47 vs +38 bp (2003-12), +41 vs +23 bp
  (2013-26), t 0.3 / 0.9. No tilt.
- 17 Dec (run N) N26 IPO market heat as sentiment (m3_ipo_heat.md): hot -> slightly lower SPY/QQQ, t -0.2..-0.8. FAIL. (FRED now refuses
  unknown/parallel series requests: money-fund and custody series not fetched; DGS10-type ids still work sequentially.)
- 17 Dec (run N) N27 PEAD shadow (scorecard, not the engine) now records the opening gap per trade and prints a 'big-gap check' line:
  gap >= 10% vs 5-10% mean excess -> forward record for the candidate 'strong = gap >= 10%' (judge after ~20 trades each).
  tools/pead_shadow.py biggap_line + 3 checks in tests/test_pead_shadow.py; suite 52/52.
- 17 Dec (run N) N28 engine core per year to 16 Dec 2026 (m4_core_years.md; MRD + 0.5 ROT + 0.5 tme + 0.5 auct, no PEAD): 2006-26 CAGR
  25.6%, Sharpe 1.43, DD -21.8% (QQQ 15.0% / -53%), beat QQQ 12/21 years. 2026 YTD +12.0% vs QQQ +4.4%, but 2026 holds the deepest DD of
  the whole history (-21.8%, old worst -17.9% in 2011). Expect less than the table (fit period).
- 17 Dec (run N) N29 2026 drawdown decomposition (m4_dd2026.md): Jul 21 -> Nov 20 2026 engine -18.5%, of which MRD -15.9% (QQQ -14.1%),
  ROT -1.0%, tme -2.6%, auct +0.6%; still -9.9% below the peak. It is the dip-buy sleeve in a falling tech market.
- 17 Dec (run N) N30 autocorr insurance vs the 2026 DD: 252d QQQ autocorr stayed < 0 until the trough (+0.01 on 20 Nov) -> x1 almost all
  the way; in-DD autocorr +0.07; 63d window positive only from ~end Sep. The insurance would not have saved 2026. No change.
- 17 Dec (run N) N31 option D in 2026 (m7_optd_2026.md): YTD -4.5% vs QQQ +4.4%; DD 28 Jan -> 20 Nov -17.9% (= backtest worst) from the
  gold leg (GLD -34.7%, rotation held 50% gold Jan-Jun, out end of Jul: -11.5 pts). Now QQQ 16% / cash 84%. Rule frozen, no change.
- 17 Dec (run N) N32 option D rotation with a mid-month SMA stop (m7_optd_rotstop.md): saves 2026 (+3.9/+7.2% vs -4.5%) but hurts 2006-15
  (Sharpe 0.97 -> 0.81/0.89, DD worse). FAIL; option D stays frozen.
- 17 Dec (run N) N33 per-sleeve 2026 YTD (m4_dd2026.md): MRD +24.4, ROT -5.1, tme -2.9, auct +0.7 (2025: +28.8 / +27.8 / +1.6 / +3.4).
- 17 Dec (run N) N34 scorecard re-run 12:45 UTC (tools/bf_scorecard.py, 3.5 min) with the new PEAD-shadow code: runs end to end; PEAD
  shadow 0 trades so far (big-gap line appears with the first trade). logs/bf_scorecard.md committed.
- 17 Dec (run N) N35 MRD into mega-cap earnings reaction days (m3_mrd_megacap_earn.md): weaker 2014-19 (QQQ/XLK), stronger 2020-26 (all),
  n 24-41, t <= 1.5. No filter.
- 17 Dec (run N) N36 first-5-days-of-January barometer (^GSPC 1951-2025, m3_jan_barometer.md): rest of year +11.7 vs +1.3% (t 2.0) then
  +12.6 vs +5.6% (t 1.2); 1 obs/year, still positive after a down start. Not tradable.
- 17 Dec (run N) N37 grain harvest seasonality (short CORN/WEAT/SOYB Jul-Sep, m3_grain_season.md): -6..-9% in 2011-18, ~+1% in 2019-26. FAIL.
- NEXT (run N, 17 Dec ~14:00 Berlin): (1) engine still OFF -> Needs Felix unchanged; (2) after the 17 Dec close (~22:15 Berlin):
  python tools/bf_scorecard.py + commit; (3) ~12 Jan 2027: python research/mission/pead_timing_check.py (season dates confirmed);
  (4) run research/mission/pead_preopen_check.py on report days 09:00-15:50 NY (logs Yahoo + Nasdaq); (5) new reachable data this run:
  Nasdaq IPO calendar (ipo_priced.csv), Nasdaq economic calendar (econ_us.csv, patchy), Nasdaq earnings history (earn_fetch.py ->
  /tmp, 149k releases, GAAP-ish EPS), Yahoo CEF NAV tickers X<sym>X; FRED refuses unknown ids (hangs) - use known ids, one at a time;
  SEC EDGAR needs a real contact e-mail (blocked). (6) PEAD rule unchanged after a same-day revert (N9 -> N16): always re-test with
  the engine's own data (Yahoo + real opens) before touching a live rule. (7) 2026 facts: engine core +12% YTD with a -21.8% DD (MRD,
  Jul-Nov); option D -4.5% YTD with a -17.9% DD (gold leg).
- 17 Dec (run N) N38 PEAD pre-open check answered (pead_preopen_check.md): at 08:22 NY nothing filled; at 08:41 NY Yahoo had GIS +13.35%
  and KMX +46.24% (release times updated to the real 07:00 / 05:00); Nasdaq still empty. -> Yahoo fills pre-open surprises within
  ~1-3 h, long before the engine's 15:50 decision (plus the 15:50 re-fetch). Open item CLOSED; keep the check on Jan report days.
- 17 Dec (run N) N39 Yahoo 'vanishing row': ACN's 17 Dec release disappeared from Yahoo's earnings table between 07:12 and 08:50 NY
  (Nasdaq still lists it). Engine sees it only if the row is back by its ~15:20 NY load. Logged in pead_preopen_check.md; watch in Jan.
- 17 Dec (run O, from 15:21 Berlin) O1 NEW DATA foreign official custody Treasuries (H.4.1, FRED WMTSECL1 - id works via fredgraph.csv;
  closes N22) -> TLT (m3_custody_tlt.md): 4-week change, Friday trade: next-week TLT-SHY diff -8 bp (t -0.4) 2008-16, +1 bp (t 0.05)
  2017-26; switch Sharpe 0.31 / 0.04 vs b&h 0.48 / -0.01. FAIL.
- 17 Dec (run O) O2 option D broker cost (m7_broker_fees.md, 1,000 EUR start, 2006-26 proxies, fees web-checked via justETF):
  IBKR ~10 orders/yr, ~14.6 EUR/yr (~1.4% of 1k; money-market leg must be XEON because IBKR pays no interest on the first 10k cash);
  Trade Republic (1 EUR/order, cash earns interest -> no XEON orders) 6.5 orders, 6.5 EUR/yr; Scalable FREE (0.99/order, Amundi/
  iShares/Xtrackers ETFs free from 250 EUR) ~2.4 EUR/yr. CAGR 10.7 / 11.1 / 11.2%. At Felix's size the broker choice is worth ~1%/yr
  of the account early on. Info for Felix (his decision; IBKR stays the plan unless he opens another depot). Re-check fees before acting.
- 17 Dec (run O) O3 MRD via zero-commission neo-broker (Scalable PRIME+ 4.99/month, EIX orders >= 250 EUR free, evening quotes to 22:00
  Berlin = can act at the 21:50 decision; m7_mrd_neobroker.md): unseen 2006-15 Sharpe never reaches QQQ b&h (0.62): best 0.71 at 10k
  with a 0.02% half spread; 1k EUR 0.29 / 3k 0.60 / 5k 0.66. Trade Republic (1 EUR/order) worse. FAIL - no new real-money MRD route;
  the CFD route (~3.5-4k USD, MOC fills) stays the only candidate.
