# MRD RSI path on 49 industries, autocorr gate (17 Dec 2026, run M)

mba.tuck.dartmouth.edu/.../49_Industry_Portfolios_daily_CSV.zip -> /tmp/claude-0/kf/). Signal per industry: RSI2 < 20 AND level > SMA200,
next-day return minus that industry's mean. Gate: the industry's own trailing 252d lag-1 autocorr < 0 (known at the close).
Question: does the autocorr gate separate good from bad dip signals across industries and eras? If yes in 1927-98 AND 1999-2026, an
'MRD on sector ETFs only when autocorr < 0' sleeve is worth a full test. Pooled t with day-clustering (mean per day first).

| period    | subset   |   signals |   days |   mean_bp |   t_daycluster |
|:----------|:---------|----------:|-------:|----------:|---------------:|
| 1927-62   | all      |     48798 |   6976 |       2.5 |           1.53 |
| 1927-62   | ac<0     |     12667 |   4754 |       9.8 |           4.41 |
| 1927-62   | ac>=0    |     36131 |   6116 |      -4.6 |          -2.74 |
| 1963-98   | all      |     58025 |   6885 |     -13.7 |         -11.44 |
| 1963-98   | ac<0     |      4900 |   2332 |      -9.8 |          -4.19 |
| 1963-98   | ac>=0    |     53125 |   6680 |     -14   |         -11.45 |
| 1999-2026 | all      |     39237 |   5112 |      -4.3 |          -2.3  |
| 1999-2026 | ac<0     |     20764 |   4222 |      -4.7 |          -2.21 |
| 1999-2026 | ac>=0    |     18473 |   4077 |      -4   |          -1.82 |
