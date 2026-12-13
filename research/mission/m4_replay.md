# Live engine code replay vs reference rules (13 Dec 2026)

Replay of the LIVE engine code (tools/bf_live.py, DRY, stubbed broker) over 2023-2026 daily data vs a plain
close-based reference of the same rules (13 Dec 2026, worker). Checks that the code the paper account runs holds the
same positions the backtests assume, for mrd (QQQ/SMH/XLK), rot (TLT/IAU), tme (VGLT) and auct (SPTL).
Stub: each day one 'bar' = the day's high/low/close, price = close, decision at 15:50 (as if the 15:50 bar were the close).
Holdings are compared after each day's run. PEAD is not covered (needs the release feed).

| sleeve   |   days |   agree |   pct |   live_pos_days |   ref_pos_days |
|:---------|-------:|--------:|------:|----------------:|---------------:|
| mrd      |    990 |     990 |   100 |             966 |            966 |
| rot      |    990 |     990 |   100 |             853 |            853 |
| tme      |    990 |     990 |   100 |             144 |            144 |
| auct     |    990 |     990 |   100 |             268 |            268 |

Mismatches (first 40):

| day   | sleeve   | live   | ref   |
|-------|----------|--------|-------|
