# Gap held vs faded (12 Dec 2026 pm, worker)

edge = 40d excess vs SPY minus survivorship baseline (%).

|                               |   ('edge', '04-12') |   ('edge', '13-19') |   ('edge', '20-26') |   ('n', '04-12') |   ('n', '13-19') |   ('n', '20-26') |
|:------------------------------|--------------------:|--------------------:|--------------------:|-----------------:|-----------------:|-----------------:|
| ('live107', 'faded')          |                1.54 |                0.65 |                0.31 |              133 |              128 |              188 |
| ('live107', 'held')           |                1.82 |                2.64 |                2.19 |              150 |              134 |              133 |
| ('live107', 'strong faded')   |                1.56 |                0.4  |                0.66 |               90 |               78 |              123 |
| ('live107', 'strong held')    |                2.32 |                3.87 |                2.62 |              114 |               77 |               93 |
| ('unseen239', 'faded')        |                0.97 |                0.71 |               -0.47 |              254 |              246 |              383 |
| ('unseen239', 'held')         |                0.83 |                0.16 |                0.35 |              369 |              266 |              367 |
| ('unseen239', 'strong faded') |                1.72 |                0.18 |                0.2  |              188 |              144 |              252 |
| ('unseen239', 'strong held')  |                0.81 |                1.06 |                1.13 |              255 |              175 |              256 |
## Verdict: keep 'held'. Held beats faded in 5 of 6 period cells for strong events (only unseen 2004-12 flips); faded strong events earn ~0.2-0.7% recently.
