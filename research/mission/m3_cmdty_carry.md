# Commodity backwardation proxy (front vs 12-month funds) (17 Dec 2026, run I)

Commodity carry/backwardation proxy (17 Dec 2026, run I). Front-month funds (USO oil, UNG gas) vs 12-month-strip funds (USL, UNL):
when the front fund beat the strip fund over the last 21 days, the curve is likely in backwardation (positive roll yield; Koijen et al.
'Carry'). Rules (monthly, decided at month-end, 0.03%/side): A long USO if USO-USL 21d > 0 else cash; B long USL same rule (strip =
less roll pain); C same for UNG/UNL; D long DBC if USO-USL 21d > 0. Periods 2008-16 / 2017-26 (UNL from 2010).
Pass = Sharpe >= 0.8 and t >= 2 in the later period, positive earlier, and above buy & hold in both.

| rule                | period   |   time_in |   n |   cagr |   sharpe |     t |   maxdd |
|:--------------------|:---------|----------:|----:|-------:|---------:|------:|--------:|
| A USO if backw.     | 2008-16  |        43 | 107 |    1   |     0.15 |  0.44 |   -38.3 |
| buy&hold USO        | 2008-16  |       100 | 108 |  -18.7 |    -0.45 | -1.34 |   -92.1 |
| B USL if backw.     | 2008-16  |        43 | 107 |    2.9 |     0.24 |  0.73 |   -35   |
| buy&hold USL        | 2008-16  |       100 | 108 |  -10.3 |    -0.23 | -0.68 |   -81.7 |
| C UNG if backw.     | 2008-16  |        48 |  82 |   -7.9 |    -0.23 | -0.59 |   -53.8 |
| buy&hold UNG        | 2008-16  |       100 | 108 |  -31.7 |    -0.83 | -2.5  |   -98.8 |
| D DBC if oil backw. | 2008-16  |        43 | 107 |   -0.5 |     0.03 |  0.1  |   -33   |
| buy&hold DBC        | 2008-16  |       100 | 108 |   -7.2 |    -0.26 | -0.77 |   -71.1 |
| A USO if backw.     | 2017-26  |        49 | 120 |    5.2 |     0.22 |  0.7  |   -29.8 |
| buy&hold USO        | 2017-26  |       100 | 120 |    3.5 |     0.26 |  0.82 |   -84.6 |
| B USL if backw.     | 2017-26  |        49 | 120 |    5.6 |     0.25 |  0.8  |   -24.9 |
| buy&hold USL        | 2017-26  |       100 | 120 |   10.1 |     0.4  |  1.25 |   -60.8 |
| C UNG if backw.     | 2017-26  |        44 | 120 |  -13.3 |    -0.27 | -0.85 |   -81.2 |
| buy&hold UNG        | 2017-26  |       100 | 120 |  -23   |    -0.25 | -0.78 |   -93.9 |
| D DBC if oil backw. | 2017-26  |        49 | 120 |    5.4 |     0.29 |  0.92 |   -13.5 |
| buy&hold DBC        | 2017-26  |       100 | 120 |    7.9 |     0.39 |  1.22 |   -37.8 |
