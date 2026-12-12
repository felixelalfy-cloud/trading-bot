# 'Fed net liquidity' (WALCL - TGA - RRP) as a timing signal (12 Dec 2026, worker) - FAIL after honest checks

## Step 1: weekly correlation (looks strong)

| sym   | signal    | per     |   weeks |   corr |    t |   fwd_if_up_bp |   fwd_if_down_bp |
|:------|:----------|:--------|--------:|-------:|-----:|---------------:|-----------------:|
| SPY   | 1w change | 2009-17 |     470 |  0.017 | 0.37 |           30.2 |             27.8 |
| SPY   | 1w change | 2018-26 |     466 |  0.091 | 1.98 |           33.5 |             18.7 |
| SPY   | 4w change | 2009-17 |     470 |  0.158 | 3.45 |           43.2 |              2   |
| SPY   | 4w change | 2018-26 |     466 |  0.144 | 3.14 |           40.7 |             12.5 |
| QQQ   | 1w change | 2009-17 |     470 |  0.048 | 1.04 |           46.2 |             31.7 |
| QQQ   | 1w change | 2018-26 |     466 |  0.068 | 1.47 |           47.6 |             21.8 |
| QQQ   | 4w change | 2009-17 |     470 |  0.119 | 2.59 |           54.1 |             12.7 |
| QQQ   | 4w change | 2018-26 |     466 |  0.137 | 2.98 |           45.9 |             25.1 |

2009-17 QQQ only after 4w liquidity rise: Sharpe 1.40, exposure 0.66 | QQQ b&h Sharpe 1.22
2018-26 QQQ only after 4w liquidity rise: Sharpe 0.71, exposure 0.49 | QQQ b&h Sharpe 0.84

## Step 2: not momentum; driven by the Fed balance sheet (WALCL), not TGA/RRP

| component   | per     |   n |   t_signal |   t_past4w |   t_past1w |   corr_signal_past4w |
|:------------|:--------|----:|-----------:|-----------:|-----------:|---------------------:|
| netliq      | 2009-17 | 470 |       3.96 |      -2.32 |      -0.46 |                 0.19 |
| netliq      | 2018-26 | 466 |       3.56 |      -0.12 |      -2.57 |                 0.01 |
| walcl       | 2009-17 | 470 |       3.98 |      -2.64 |      -0.42 |                 0.28 |
| walcl       | 2018-26 | 466 |       3.23 |      -0.19 |      -2.46 |                 0.02 |
| minus_tga   | 2009-17 | 470 |       0.83 |      -1.71 |      -0.23 |                -0.03 |
| minus_tga   | 2018-26 | 466 |       0.1  |      -0.35 |      -1.98 |                -0.13 |
| minus_rrp   | 2009-17 | 470 |       0.86 |      -1.72 |      -0.22 |                -0.02 |
| minus_rrp   | 2018-26 | 466 |      -0.01 |      -0.36 |      -1.98 |                 0.16 |

## Step 3: robustness (year-block bootstrap; the signal is a persistent QE/QT regime)

| per     | sample          |   weeks |   up_share |   diff_bp |   boot_p_le0 |
|:--------|:----------------|--------:|-----------:|----------:|-------------:|
| 2009-17 | all             |     470 |       0.66 |      41.2 |        0.058 |
| 2009-17 | ex 2020         |     470 |       0.66 |      41.2 |        0.055 |
| 2009-17 | ex big-QE weeks |     358 |       0.6  |      14.8 |        0.228 |
| 2018-26 | all             |     466 |       0.49 |      28.2 |        0.096 |
| 2018-26 | ex 2020         |     414 |       0.47 |      40.4 |        0.02  |
| 2018-26 | ex big-QE weeks |     431 |       0.47 |      21.7 |        0.229 |

2009-17 tilt 1.5/0.5: Sharpe 1.22, ret 22.1%/yr, avg weight 1.16 | SPY 1x: Sharpe 0.99, ret 15.2%/yr
2018-26 tilt 1.5/0.5: Sharpe 0.76, ret 17.0%/yr, avg weight 0.99 | SPY 1x: Sharpe 0.75, ret 13.8%/yr

Verdict: the naive weekly t (3.1-3.5 in both halves) is inflated by persistence: the 4-week change is a QE/QT regime variable with few independent episodes. Year-block bootstrap p = 0.06 / 0.10; without big-QE weeks p 0.23. A 1.5x/0.5x SPY tilt gives the same Sharpe as SPY in 2018-26 (0.76 vs 0.75; extra return only from extra risk); QQQ-only-when-rising Sharpe 0.71 < 0.84 b&h. Data are WALCL-dated Wednesday, used from Friday close (no look-ahead). FAIL; idea: the real driver is QE pace, which is announced (FOMC) - not a trading edge.
