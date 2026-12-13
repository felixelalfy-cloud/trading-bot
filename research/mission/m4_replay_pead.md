# Live PEAD code replay vs research sim (13 Dec 2026)

Replay of the LIVE PEAD code (tools/bf_live.py s_pead/pead_exits + tools/pead.py, DRY, stubbed broker) over 2023-2026
vs the research capacity sim (pead_widen_sim.py logic: gap >= 5%, held, surprise > 0; pead all events, peadw strong only;
max 5 open shared; strong 10% / weak 5%) (13 Dec 2026, worker).
Releases are stubbed from the research event files (release 08:00 NY on the reaction day); price at 15:50 = daily close.

- Engine trades 88, reference trades 89, both 85, engine only 3, ref only 4.
- Qualifying events 2023-26 (before capacity): 252; engine took 88 of them; engine trades not qualifying: 0.

Differences:

| day        | sym   | side        |
|:-----------|:------|:------------|
| 2024-12-13 | AVGO  | ref only    |
| 2025-02-03 | IDXX  | engine only |
| 2025-02-07 | EXPE  | ref only    |
| 2025-02-13 | MGM   | ref only    |
| 2025-03-04 | OKTA  | engine only |
| 2025-03-13 | DG    | ref only    |
| 2025-03-14 | CCI   | engine only |
