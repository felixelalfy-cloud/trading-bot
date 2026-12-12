"""12 Dec 2026: refresh research/brute/auctions_30y.json (30-year Treasury auction dates, bonds + 30y TIPS, incl. reopenings)
for the paper engine's pre-auction short sleeve 'auct' (research/mission/m3_auction_*.md).
Source: Treasury's official tentative auction schedule PDF (about 4-5 months ahead). Keeps past dates, adds new ones.
Usage: python tools/auction_dates.py [pdf_path]   (needs pdftotext; downloads the PDF when no path is given)."""
import json, os, re, subprocess, sys, tempfile, urllib.request
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research/brute/auctions_30y.json")
URL = "https://home.treasury.gov/system/files/221/Tentative-Auction-Schedule.pdf"
ROW = re.compile(r"^\s*30-Year (BOND|TIPS)\b.*?\w{3}, (\w{3} \d{2}, \d{4})\s+\w{3}, (\w{3} \d{2}, \d{4})")


def parse(text):
    """-> sorted list of auction dates (YYYY-MM-DD) of 30-year bonds and 30-year TIPS. Columns: announcement, auction, issue..."""
    out = set()
    for line in text.splitlines():
        m = ROW.match(line)
        if m: out.add(datetime.strptime(m.group(3), "%b %d, %Y").strftime("%Y-%m-%d"))
    return sorted(out)


UPCOMING = "https://www.treasurydirect.gov/TA_WS/securities/upcoming?format=json"


def parse_upcoming(rows):
    """TreasuryDirect 'upcoming' JSON (announced + about-to-be-announced auctions) -> sorted 30-year auction dates
    (bonds and TIPS, new issues and reopenings: securityTermYear >= 29)."""
    out = set()
    for r in rows or []:
        try:
            if int(r.get("securityTermYear") or 0) >= 29 and r.get("competitiveAuctionCloseDate"):
                out.add(r["competitiveAuctionCloseDate"][:10])
        except (TypeError, ValueError):
            continue
    return sorted(out)


def upcoming_30y(timeout=10):
    """Live supplement for the engine: 30y auction dates TreasuryDirect lists as upcoming (about 1-2 weeks ahead). [] on any error."""
    try:
        with urllib.request.urlopen(UPCOMING, timeout=timeout) as f:
            return parse_upcoming(json.load(f))
    except Exception:
        return []


def nyse_days(start, end):
    """Approximate NYSE trading days (federal holidays without Columbus/Veterans Day, plus Good Friday). For reports only;
    the engine uses Alpaca's real calendar."""
    import pandas as pd
    from pandas.tseries.holiday import USFederalHolidayCalendar, GoodFriday
    cal = USFederalHolidayCalendar()
    hol = cal.holidays(start, end, return_name=True)
    hol = set(hol[~hol.str.contains("Columbus|Veterans")].index.date)
    hol |= set(GoodFriday.dates(start, end).date)
    return [d.date() for d in pd.bdate_range(start, end) if d.date() not in hol]


def next_windows(today, n=3, pre=5, path=OUT):
    """Markdown table of the next n pre-auction short windows (entry day -5 at 15:50, cover on the auction day)."""
    from datetime import date, timedelta
    dates = [date.fromisoformat(x) for x in json.load(open(path))["dates"]]
    td = nyse_days(today - timedelta(days=15), max(dates + [today]) + timedelta(days=5))
    rows = ["| auction | short at 15:50 on | cover at 15:50 on |", "|---|---|---|"]
    for a in sorted(dates):
        if a < today or a not in td: continue
        i = td.index(a)
        rows.append(f"| {a:%a %d %b %Y} | {td[i - pre]:%a %d %b} | {a:%a %d %b} |")
        if len(rows) - 2 >= n: break
    left = [d for d in dates if d >= today]
    note = "" if len(left) >= 2 else "\n\nWARNING: fewer than 2 future auction dates known -> run tools/auction_dates.py"
    return "\n".join(rows) + note


def main():
    if len(sys.argv) > 1: pdf = sys.argv[1]
    else:
        pdf = os.path.join(tempfile.mkdtemp(), "sched.pdf")
        urllib.request.urlretrieve(URL, pdf)
    txt = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True, check=True).stdout
    new = parse(txt)
    if not new: sys.exit("no 30-year rows found - layout changed? file left unchanged")
    old = json.load(open(OUT)) if os.path.exists(OUT) else {"dates": []}
    dates = sorted(set(old.get("dates", [])) | set(new))
    json.dump({"source": URL, "updated": datetime.now().strftime("%Y-%m-%d"),
               "note": "30-year Treasury bond + 30y TIPS auction dates (incl. reopenings), same set as research/mission/auction_dates_30y.csv",
               "dates": dates}, open(OUT, "w"), indent=1)
    print(f"{len(new)} dates in the PDF, {len(dates)} in {OUT}; last {dates[-1]}")


if __name__ == "__main__":
    main()
