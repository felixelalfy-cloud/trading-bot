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
