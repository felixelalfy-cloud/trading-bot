# Energy inventory surprises (17 Dec 2026, run N)

17 Dec 2026 (worker, run N): energy inventory SURPRISES (actual - consensus, Nasdaq economic calendar econ_us.csv).
Crude Oil Inventories (Wed 10:30) -> USO; Natural Gas Storage (Thu 10:30) -> UNG. Bigger build than expected = bearish.
z = surprise / expanding std (>= 20 past obs). Tests per period 2011-18 / 2019-26: same-day reaction (close d-1 -> d) and DRIFT
from the close of d to the close of d+1 and d+3 (what a 15:50 engine could trade). Pass = drift slope |t| >= 2, same sign, both periods.

| event                 | asset   | period   | horizon   |   n |   bp_per_z |     t |
|:----------------------|:--------|:---------|:----------|----:|-----------:|------:|
| Crude Oil Inventories | USO     | 2011-18  | react d   | 245 |       -2.3 | -0.22 |
| Crude Oil Inventories | USO     | 2011-18  | drift d+1 | 245 |        5.4 |  0.54 |
| Crude Oil Inventories | USO     | 2011-18  | drift d+3 | 245 |       -7.7 | -0.42 |
| Crude Oil Inventories | USO     | 2019-26  | react d   |  71 |        7.8 |  0.42 |
| Crude Oil Inventories | USO     | 2019-26  | drift d+1 |  71 |        8.3 |  0.5  |
| Crude Oil Inventories | USO     | 2019-26  | drift d+3 |  71 |        9.3 |  0.25 |
| Natural Gas Storage   | UNG     | 2011-18  | react d   | 229 |        1.2 |  0.06 |
| Natural Gas Storage   | UNG     | 2011-18  | drift d+1 | 229 |        7.8 |  0.35 |
| Natural Gas Storage   | UNG     | 2011-18  | drift d+3 | 229 |       69.3 |  1.77 |
| Natural Gas Storage   | UNG     | 2019-26  | react d   |  65 |      -17.8 | -0.41 |
| Natural Gas Storage   | UNG     | 2019-26  | drift d+1 |  65 |       54   |  0.88 |
| Natural Gas Storage   | UNG     | 2019-26  | drift d+3 |  65 |      106.3 |  1.2  |

Verdict: FAIL / data doubt. Even the same-day reaction is ~0 (t -0.2..0.4), where a real surprise should push USO/UNG down hard on a bigger
build -> the calendar's consensus or dates for these weekly series look unreliable (and coverage drops to ~10/yr after 2018). No drift either.
