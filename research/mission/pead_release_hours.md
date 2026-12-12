# PEAD release-time check (12 Dec 2026, worker)

yfinance earnings timestamps (last 12 per name) for all 346 PEAD names, NY time: 0 fetch errors, 0 midnight (date-only) stamps.
Hours: 02-11h BMO 4,889; 16-23h AMC 3,374; 12-15h midday 36 (engine -> next session, same as research). Count by hour:
2h 5, 3h 10, 4h 2, 5h 48, 6h 2,587, 7h 1,705, 8h 477, 9h 40, 10h 13, 11h 2, 12h 16, 13h 10, 14h 4, 15h 6, 16h 3,240, 17h 94, 18h 6, 19h 12, 20h 17, 21h 2, 22h 2, 23h 1.
Verdict: the noon split in tools/pead.reaction_day cannot mis-date a report because of missing times; no change.
