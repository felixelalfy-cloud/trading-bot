# L1 factor momentum (Ken French factors, gross, long-short paper factors)

lb  1m TSFM                 1964-1994: mean  9.47%/yr  Sharpe  1.56  t  8.64  n 369
lb  1m TSFM                 1995-2026: mean  5.09%/yr  Sharpe  0.60  t  3.33  n 373
lb  1m equal-weight all 5   1964-1994: mean  5.07%/yr  Sharpe  1.49  t  8.27  n 372
lb  1m equal-weight all 5   1995-2026: mean  2.52%/yr  Sharpe  0.46  t  2.58  n 382
lb  1m TSFM - EW            1964-1994: mean  4.46%/yr  Sharpe  0.92  t  5.11  n 369
lb  1m TSFM - EW            1995-2026: mean  2.48%/yr  Sharpe  0.35  t  1.97  n 373
lb  1m CSFM top-bottom      1964-1994: mean 10.24%/yr  Sharpe  1.05  t  5.84  n 372
lb  1m CSFM top-bottom      1995-2026: mean  3.02%/yr  Sharpe  0.22  t  1.24  n 382

lb 12m TSFM                 1964-1994: mean  6.81%/yr  Sharpe  1.18  t  6.54  n 366
lb 12m TSFM                 1995-2026: mean  3.93%/yr  Sharpe  0.45  t  2.51  n 380
lb 12m equal-weight all 5   1964-1994: mean  5.07%/yr  Sharpe  1.49  t  8.27  n 372
lb 12m equal-weight all 5   1995-2026: mean  2.52%/yr  Sharpe  0.46  t  2.58  n 382
lb 12m TSFM - EW            1964-1994: mean  1.76%/yr  Sharpe  0.47  t  2.61  n 366
lb 12m TSFM - EW            1995-2026: mean  1.38%/yr  Sharpe  0.21  t  1.16  n 380
lb 12m CSFM top-bottom      1964-1994: mean  6.35%/yr  Sharpe  0.65  t  3.61  n 366
lb 12m CSFM top-bottom      1995-2026: mean  3.55%/yr  Sharpe  0.29  t  1.61  n 382


## ETF version (MTUM VLUE QUAL USMV IWM SIZE vs SPY, 1m relative momentum, 0.03%/side)
rule CAGR  11.2%  Sharpe 0.78  n 159
SPY  CAGR  13.2%  Sharpe 0.93  n 159
rule-SPY mean -1.68%/yr t -0.94
  2014-2019: rule-SPY -0.19%/yr t -0.13
  2020-2026: rule-SPY -2.76%/yr t -0.88

French TSFM-EW 1m in recent years: 2010-26 +1.07%/yr t 0.8; 2015-26 +1.08%/yr t 0.6 (edge faded).
VERDICT L1: FAIL. Strong on paper long-short factors before 1995 (t 5), weak since (t 2.0 -> 0.6 after 2015),
and the long-only ETF version lags SPY (-1.7%/yr, t -0.9). Not usable for IBKR or the paper engine.
