# Weekday / report-day check: grains, ags, oil, gold, copper, gas (12 Dec 2026, worker) - FAIL

|                 |   2011-18 |   2019-26 |
|:----------------|----------:|----------:|
| ('CORN', 'Mon') |      0.87 |      0.35 |
| ('CORN', 'Tue') |      0.55 |     -0.74 |
| ('CORN', 'Wed') |     -1.75 |      0.15 |
| ('CORN', 'Thu') |     -1.06 |     -0.09 |
| ('CORN', 'Fri') |      1.37 |      0.35 |
| ('WEAT', 'Mon') |      0.21 |      0.74 |
| ('WEAT', 'Tue') |      1.29 |     -0.15 |
| ('WEAT', 'Wed') |     -1.62 |     -0.46 |
| ('WEAT', 'Thu') |     -0.84 |     -0.08 |
| ('WEAT', 'Fri') |      0.95 |     -0.11 |
| ('SOYB', 'Mon') |     -0.06 |      0.82 |
| ('SOYB', 'Tue') |      1.44 |     -0.13 |
| ('SOYB', 'Wed') |     -0.79 |      0.06 |
| ('SOYB', 'Thu') |      0.2  |     -0.81 |
| ('SOYB', 'Fri') |     -0.87 |      0.04 |
| ('DBA', 'Mon')  |      0.03 |      0.06 |
| ('DBA', 'Tue')  |      0.56 |      2.04 |
| ('DBA', 'Wed')  |     -0.29 |      0.24 |
| ('DBA', 'Thu')  |     -0.84 |     -1.71 |
| ('DBA', 'Fri')  |      0.59 |     -0.58 |
| ('USO', 'Mon')  |     -2.59 |     -0.73 |
| ('USO', 'Tue')  |      0.98 |     -0.44 |
| ('USO', 'Wed')  |      0.37 |     -0.74 |
| ('USO', 'Thu')  |      0.15 |      1.57 |
| ('USO', 'Fri')  |      1.01 |      0.52 |
| ('GLD', 'Mon')  |     -0.57 |      0.13 |
| ('GLD', 'Tue')  |     -0.55 |      0.15 |
| ('GLD', 'Wed')  |     -1.2  |      0.63 |
| ('GLD', 'Thu')  |     -0.09 |     -0.47 |
| ('GLD', 'Fri')  |      2.3  |     -0.41 |
| ('CPER', 'Mon') |     -1.55 |      1.59 |
| ('CPER', 'Tue') |      0.43 |     -0.99 |
| ('CPER', 'Wed') |     -0.51 |     -0.32 |
| ('CPER', 'Thu') |     -0.54 |     -1.28 |
| ('CPER', 'Fri') |      1.41 |      1.07 |
| ('UNG', 'Mon')  |     -1.23 |      1.69 |
| ('UNG', 'Tue')  |      1.86 |     -0.45 |
| ('UNG', 'Wed')  |      0.49 |      0.22 |
| ('UNG', 'Thu')  |     -1.13 |     -1.72 |
| ('UNG', 'Fri')  |      0.25 |     -0.16 |

same sign |t|>=2 both: 0


Verdict: 0 of 40 weekday cells hold in both halves; 3 single-half |t| > 2 = chance level. UNG Thursday rows above for reference. FAIL (grain/oil/metal weekdays).
