# Virtual Topstep 50K evaluations on NQ (paper, no money)
Updated 2026-12-11T16:02-05:00 NY.

## ORB: 1 passed, 2 failed, virtual cost $345
- Current attempt #4 (since 2026-12-10): day 1/10, profit $-494, best day $0, floor $48,000
- Attempt #1 2026-11-02 -> 2026-11-09: PASS in 6 days (profit $3,288)
- Attempt #2 2026-11-10 -> 2026-11-23: FAIL: 10 days over, profit $1,805 (profit $1,805)
- Attempt #3 2026-11-24 -> 2026-12-09: FAIL: 10 days over, profit $-1,978 (profit $-1,978)
  - 2026-12-10 SHORT 6 MNQ 10:20-10:20 -40.5 pts = $-494 (stop) ORB rule

## ORBG: 0 passed, 1 failed, virtual cost $98
- Current attempt #2 (since 2026-12-07): day 4/10, profit $-494, best day $0, floor $48,000
- Attempt #1 2026-11-19 -> 2026-12-04: FAIL: 10 days over, profit $-1,978 (profit $-1,978)
  - 2026-12-10 SHORT 6 MNQ 10:20-10:20 -40.5 pts = $-494 (stop) ORB rule

## SIGG: 0 passed, 1 failed, virtual cost $98
- Current attempt #2 (since 2026-12-10): day 1/10, profit $967, best day $967, floor $48,967
- Attempt #1 2026-11-24 -> 2026-12-09: FAIL: 10 days over, profit $-920 (profit $-920)
  - 2026-12-10 SHORT 1 MNQ 10:20-13:30 +484.2 pts = $+967 (target) ORB rule

## TREND: 0 passed, 2 failed, virtual cost $147
- Current attempt #3 (since 2026-12-02): day 7/10, profit $-1,884, best day $88, floor $48,000
- Attempt #1 2026-11-02 -> 2026-11-13: FAIL: 10 days over, profit $-1,865 (profit $-1,865)
- Attempt #2 2026-11-16 -> 2026-12-01: FAIL: 10 days over, profit $366 (profit $366)
  - 2026-12-03 LONG 2 MNQ 11:00-15:55 -26.0 pts = $-107 (15:55 close) TREND rule
  - 2026-12-04 SHORT 2 MNQ 11:00-11:35 -179.5 pts = $-721 (stop) TREND rule
  - 2026-12-07 SHORT 2 MNQ 11:00-15:55 +22.8 pts = $+88 (15:55 close) TREND rule
  - 2026-12-08 SHORT 2 MNQ 11:00-12:40 -157.2 pts = $-632 (stop) TREND rule
  - 2026-12-09 LONG 2 MNQ 11:00-11:55 -127.5 pts = $-513 (stop) TREND rule
  - note: 2026-12-10 TREND: size 0 (1 MNQ = $251 risk, allowed $99, room $99)

## CLAUDE: 0 passed, 2 failed, virtual cost $147
- Current attempt #3 (since 2026-12-07): day 4/10, profit $556, best day $514, floor $48,556
- Attempt #1 2026-11-05 -> 2026-11-18: FAIL: 10 days over, profit $-1,296 (profit $-1,296)
- Attempt #2 2026-11-19 -> 2026-12-04: FAIL: 10 days over, profit $-1,053 (profit $-1,053)
  - 2026-12-07 SHORT 1 MNQ 12:30-15:55 -79.0 pts = $-159 (15:55 close) [trend] break under day low 26,410 WITH the gap, price under
  - 2026-12-09 LONG 1 MNQ 10:00-11:55 -120.5 pts = $-242 (stop) [orb] gap filled, over VWAP; buy break of OR high 26,860, sm
  - 2026-12-09 SHORT 1 MNQ 12:00-15:15 +222.5 pts = $+444 (target) [trend] if morning long stops out under 26,755: reverse shor
  - 2026-12-10 SHORT 1 MNQ 12:10-15:55 +257.8 pts = $+514 (15:55 close) [trend] AI-capex selloff, NQ -1% from open, 310 pts under VW
  - note: 2026-12-09 nq1152a: risk $250 < 1 MNQ ($276) -> rounded up to 1 MNQ
  - note: 2026-12-10 nq0952a: not filled
  - note: 2026-12-10 nq1152a: risk $300 < 1 MNQ ($362) -> rounded up to 1 MNQ
