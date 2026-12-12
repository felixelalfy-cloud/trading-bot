# M4 decision rule: how long until the paper test means something (12 Dec 2026, worker)

Core = MRD + 0.5 ROT, EOD rules of tools/core_shadow.py, 0.03%/side.

- 2005-2015: CAGR 14.2%, Sharpe 1.00, vol 14.4%, maxDD -19.0%, QQQ Sharpe 0.64
- 2016-2026: CAGR 27.5%, Sharpe 1.45, vol 17.9%, maxDD -20.2%, QQQ Sharpe 0.85

Block bootstrap (21-day blocks) of unseen 2005-15 days. 'dead' = same returns with the mean removed (Sharpe 0).

|   months |   ret_p10 |   ret_med |   ret_p90 |   p_ret_pos |   p_beat_qqq |   dd_p05 |   dead_p_ret_pos |   dead_p_sh_gt_08 |   live_p_sh_gt_08 |
|---------:|----------:|----------:|----------:|------------:|-------------:|---------:|-----------------:|------------------:|------------------:|
|        1 |      -2.7 |       1   |       5   |        64.6 |         45.8 |     -6.7 |             48   |              38.1 |              55.5 |
|        3 |      -4.1 |       3.1 |      12   |        72.2 |         48.6 |    -12.5 |             46.1 |              31.3 |              55.8 |
|        6 |      -4.3 |       6.8 |      20.2 |        77.9 |         48.6 |    -15.7 |             45.5 |              25.2 |              57.9 |
|       12 |      -3.4 |      14.3 |      35.5 |        85.3 |         52.2 |    -19.7 |             46.3 |              18   |              60.6 |
|       24 |       3.5 |      29.9 |      64.8 |        93.1 |         54.6 |    -23.8 |             45.4 |              10.6 |              63   |
## Verdict
- Even after 12 months a DEAD strategy (Sharpe 0) shows Sharpe > 0.8 in 18% of paths; a live one (unseen Sharpe 1.0) only in 61%. After 24 months: 11% vs 63%. The forward test cannot prove the edge statistically in any useful time.
- So the paper test is an EXECUTION check, not an edge test: (1) fills vs close (slippage <= ~5 bp), (2) live decisions = EOD rule (bug check), (3) no losses outside the bootstrap band. The edge proof stays the unseen backtest (2005-15 t 2-3).
- Rule (fixed now, before data): after 3 months (mid-March 2027) PASS if slippage <= 5 bp, agreement >= 90%, and drawdown never worse than the 5% band (-12.5% at 3 months, -15.7% at 6, -19.7% at 12). STOP & review if the drawdown breaks the band for its horizon.
- Do not judge on return vs QQQ: the core beats QQQ in only ~46-55% of 1-24 month windows even when it works.
