"""17 Dec 2026 (run K): guard for .github/workflows/bf_live.yml start crons (GitHub cron = UTC). For sample winter AND summer
weekdays (US DST) at least 4 scheduled starts must fall inside the NY window 13:00-15:45 (engine waits / hands over, decides
at 15:50), and the half days must have a start before 12:40 NY. Pure text parsing, no yaml/croniter needed."""
import os, re, sys
from datetime import datetime, date, timedelta, timezone
from zoneinfo import ZoneInfo
NY = ZoneInfo("America/New_York")
ok = True
def check(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)

txt = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".github", "workflows", "bf_live.yml")).read()
crons = re.findall(r'^\s*-\s*cron:\s*"([^"]+)"', txt, re.M)
check("crons found", len(crons) >= 5)

def field(spec, lo, hi):
    out = set()
    for part in spec.split(","):
        if part == "*": out |= set(range(lo, hi + 1))
        elif "-" in part: a, b = part.split("-"); out |= set(range(int(a), int(b) + 1))
        else: out.add(int(part))
    return out
P = []
for c in crons:
    f = c.split()
    check(f"cron has 5 fields: {c}", len(f) == 5)
    P.append((field(f[0], 0, 59), field(f[1], 0, 23), field(f[2], 1, 31), field(f[3], 1, 12), {d % 7 for d in field(f[4], 0, 7)}))

def starts(day):
    """UTC cron fire times on the UTC days around the NY date, returned in NY time on that NY date."""
    res = []
    for off in (-1, 0, 1):
        u = day + timedelta(days=off)
        for mins, hrs, dom, mon, dow in P:
            if u.day not in dom or u.month not in mon or (u.isoweekday() % 7) not in dow: continue
            for h in hrs:
                for m in mins:
                    t = datetime(u.year, u.month, u.day, h, m, tzinfo=timezone.utc).astimezone(NY)
                    if t.date() == day: res.append(t.hour * 60 + t.minute)
    return sorted(res)

for d, label in ((date(2027, 1, 12), "winter Tue"), (date(2027, 3, 16), "US summer / EU winter Tue"), (date(2027, 7, 14), "summer Wed"),
                 (date(2027, 11, 9), "winter Tue (after US DST end)"), (date(2027, 3, 12), "winter Fri")):
    n = [s for s in starts(d) if 13 * 60 <= s <= 15 * 60 + 45]
    check(f"{label} {d}: >= 4 starts 13:00-15:45 NY (got {len(n)})", len(n) >= 4)
for d in (date(2026, 12, 24), date(2027, 11, 26), date(2028, 7, 3), date(2028, 11, 24)):
    n = [s for s in starts(d) if 11 * 60 + 30 <= s <= 12 * 60 + 40]
    check(f"half day {d}: a start 11:30-12:40 NY (got {len(n)})", len(n) >= 1)
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
