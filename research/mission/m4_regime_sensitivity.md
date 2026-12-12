# Sensitivity: MRD in 'high CPI + flat Fed balance sheet' for other thresholds (12 Dec 2026, worker)

|   cpi_gt |   bs_abs_le |   days |   sharpe_in |   sharpe_out |   years |
|---------:|------------:|-------:|------------:|-------------:|--------:|
|    0.025 |       0.005 |    310 |       -0.61 |         1.21 |       9 |
|    0.025 |       0.01  |    651 |        0.27 |         1.21 |      10 |
|    0.025 |       0.02  |   1186 |        0.85 |         1.17 |      12 |
|    0.03  |       0.005 |    229 |       -0.96 |         1.22 |       8 |
|    0.03  |       0.01  |    514 |        0.01 |         1.23 |       9 |
|    0.03  |       0.02  |    847 |        0.53 |         1.21 |       9 |
|    0.035 |       0.005 |    199 |       -0.91 |         1.2  |       6 |
|    0.035 |       0.01  |    437 |       -0.08 |         1.23 |       7 |
|    0.035 |       0.02  |    707 |        0.58 |         1.19 |       7 |

Read: in all 9 threshold pairs MRD is weaker inside the regime than outside (in 0.85 .. -0.96 vs out 1.17-1.23). The flatter the balance sheet, the worse (|13w change| <= 0.5%: Sharpe -0.6..-1.0, 200-310 days). Today the balance sheet is +0.04% over 13 weeks and CPI 3.7% -> the tightest, worst bucket. Direction is robust; size is not (few hundred days, 6-10 calendar years). Kept as expectation only; a gate would be fit after looking. Forward test decides.
