# Trading Mission – working notes (public repo: no account numbers / personal data)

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

## Next
- M2 sprawl cut. M3 edge #2/#3 (trend-following crash hedge, TOM, vol-managed QQQ). For IBKR small account: low-turnover only (monthly rebalance), because fees kill high turnover.
