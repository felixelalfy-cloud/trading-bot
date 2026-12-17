"""17 Dec 2026 (run M): ECB monetary policy decision dates 1999-2026 from ecb.europa.eu/press/govcdec/mopo/<year>/html/index_include.en.html
(English decision press releases pr/mpYYMMDD). Writes ecb_dates.csv."""
import re, urllib.request, pandas as pd, os
out = set()
for y in range(1999, 2027):
    h = urllib.request.urlopen(f"https://www.ecb.europa.eu/press/govcdec/mopo/{y}/html/index_include.en.html", timeout=30).read().decode("utf8", "ignore")
    for m in re.findall(r'[/.](?:pr|mp)(\d{6})[^"/]*\.en\.html', h):
        d = pd.Timestamp("20" + m[:2] + "-" + m[2:4] + "-" + m[4:]) if int(m[:2]) < 50 else pd.Timestamp("19" + m)
        if d.year == y: out.add(d)
s = pd.Series(sorted(out), name="date")
s.to_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ecb_dates.csv"), index=False)
print(s.groupby(s.dt.year).size().to_dict())
