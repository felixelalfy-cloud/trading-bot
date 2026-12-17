"""17 Dec 2026 (run K): market-calendar lists are copied in several tools; keep them in step (official NYSE list, ICE release
23 Dec 2025, for 2026-2028). Pure data check, no network."""
import os, sys, re
from datetime import date
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
ok = True
def check(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)

NYSE = {  # full-day closures
    "2026-01-01", "2026-01-19", "2026-02-16", "2026-04-03", "2026-05-25", "2026-06-19", "2026-07-03", "2026-09-07", "2026-11-26", "2026-12-25",
    "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18", "2027-07-05", "2027-09-06", "2027-11-25", "2027-12-24",
    "2028-01-17", "2028-02-21", "2028-04-14", "2028-05-29", "2028-06-19", "2028-07-04", "2028-09-04", "2028-11-23", "2028-12-25"}
HALF = {"2026-11-27", "2026-12-24", "2027-11-26", "2028-07-03", "2028-11-24"}   # 13:00 NY close

check("official lists: no weekend dates", all(date.fromisoformat(d).weekday() < 5 for d in NYSE | HALF))
check("no day is both a holiday and a half day", not (NYSE & HALF))
import cfd_shadow, bf_scorecard, live_scorecard
check("cfd_shadow.NYSE_HOL == official 2026-28", set(cfd_shadow.NYSE_HOL) == NYSE)
sc = {str(d) for d in bf_scorecard.NYSE_HOLIDAYS}
check("bf_scorecard holidays == official from 25 Dec 2026", sc == {d for d in NYSE if d >= "2026-12-25"})
check("live_scorecard HALF_DAYS == official", set(live_scorecard.HALF_DAYS) == HALF)
yml = open(os.path.join(ROOT, ".github", "workflows", "bf_live.yml")).read()
cases = set(re.findall(r"(\d{4}-\d{2}-\d{2})", " ".join(l for l in yml.splitlines() if l.strip().startswith("case"))))
check("bf_live.yml half-day guard covers every half day from 24 Dec 2026", {d for d in HALF if d >= "2026-12-24"} <= cases)

# 17 Dec 2026 (run M): Xetra closures (Deutsche Boerse: New Year, Good Friday, Easter Monday, 1 May, 24/25/26 Dec, 31 Dec; weekday ones)
XETRA = {"2026-01-01", "2026-04-03", "2026-04-06", "2026-05-01", "2026-12-24", "2026-12-25", "2026-12-31",
         "2027-01-01", "2027-03-26", "2027-03-29", "2027-12-24", "2027-12-31",
         "2028-04-14", "2028-04-17", "2028-05-01", "2028-12-25", "2028-12-26", "2029-01-01"}
import optd_ticket
check("optd_ticket.XETRA_HOL == official Xetra 2026-28 (+1 Jan 2029)", {str(d.date()) for d in optd_ticket.XETRA_HOL} == XETRA)
# tripwire: the copied calendars end with 2028 -> CI fails from 1 Jul 2028 so a worker adds 2029 in time
last = max(int(d[:4]) for d in NYSE)
check(f"calendar lists still cover the coming 6 months (end {last}; extend all copies in mid-{last})", date.today() < date(last, 7, 1))
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
