# TEST C2 - pre-FOMC announcement drift (Lucca & Moench style).
# Scheduled FOMC decision days 1994-2026 (statement day = 2nd day of 2-day meetings).
# Unscheduled moves (e.g. 1994-04-18, 1998-10-15, 2001-01-03/04-18/09-17, 2008-01-22/10-08,
# 2020-03-03/03-15) are EXCLUDED. Announcement time was ~2:15 pm ET until 2012, 2:00 pm from 2013.
# Dates are hardcoded from memory; least sure about 1994-1999 (could be off by a day in a few cases).
import yfinance as yf, pandas as pd, numpy as np

OUT = "research/pre_fomc_results.txt"
SPY_COST, NQ_COST, MNQ, SPLIT = 0.02, 1.0, 2.0, "2011-01-01"
FOMC = """
1994-02-04 1994-03-22 1994-05-17 1994-07-06 1994-08-16 1994-09-27 1994-11-15 1994-12-20
1995-02-01 1995-03-28 1995-05-23 1995-07-06 1995-08-22 1995-09-26 1995-11-15 1995-12-19
1996-01-31 1996-03-26 1996-05-21 1996-07-03 1996-08-20 1996-09-24 1996-11-13 1996-12-17
1997-02-05 1997-03-25 1997-05-20 1997-07-02 1997-08-19 1997-09-30 1997-11-12 1997-12-16
1998-02-04 1998-03-31 1998-05-19 1998-07-01 1998-08-18 1998-09-29 1998-11-17 1998-12-22
1999-02-03 1999-03-30 1999-05-18 1999-06-30 1999-08-24 1999-10-05 1999-11-16 1999-12-21
2000-02-02 2000-03-21 2000-05-16 2000-06-28 2000-08-22 2000-10-03 2000-11-15 2000-12-19
2001-01-31 2001-03-20 2001-05-15 2001-06-27 2001-08-21 2001-10-02 2001-11-06 2001-12-11
2002-01-30 2002-03-19 2002-05-07 2002-06-26 2002-08-13 2002-09-24 2002-11-06 2002-12-10
2003-01-29 2003-03-18 2003-05-06 2003-06-25 2003-08-12 2003-09-16 2003-10-28 2003-12-09
2004-01-28 2004-03-16 2004-05-04 2004-06-30 2004-08-10 2004-09-21 2004-11-10 2004-12-14
2005-02-02 2005-03-22 2005-05-03 2005-06-30 2005-08-09 2005-09-20 2005-11-01 2005-12-13
2006-01-31 2006-03-28 2006-05-10 2006-06-29 2006-08-08 2006-09-20 2006-10-25 2006-12-12
2007-01-31 2007-03-21 2007-05-09 2007-06-28 2007-08-07 2007-09-18 2007-10-31 2007-12-11
2008-01-30 2008-03-18 2008-04-30 2008-06-25 2008-08-05 2008-09-16 2008-10-29 2008-12-16
2009-01-28 2009-03-18 2009-04-29 2009-06-24 2009-08-12 2009-09-23 2009-11-04 2009-12-16
2010-01-27 2010-03-16 2010-04-28 2010-06-23 2010-08-10 2010-09-21 2010-11-03 2010-12-14
2011-01-26 2011-03-15 2011-04-27 2011-06-22 2011-08-09 2011-09-21 2011-11-02 2011-12-13
2012-01-25 2012-03-13 2012-04-25 2012-06-20 2012-08-01 2012-09-13 2012-10-24 2012-12-12
2013-01-30 2013-03-20 2013-05-01 2013-06-19 2013-07-31 2013-09-18 2013-10-30 2013-12-18
2014-01-29 2014-03-19 2014-04-30 2014-06-18 2014-07-30 2014-09-17 2014-10-29 2014-12-17
2015-01-28 2015-03-18 2015-04-29 2015-06-17 2015-07-29 2015-09-17 2015-10-28 2015-12-16
2016-01-27 2016-03-16 2016-04-27 2016-06-15 2016-07-27 2016-09-21 2016-11-02 2016-12-14
2017-02-01 2017-03-15 2017-05-03 2017-06-14 2017-07-26 2017-09-20 2017-11-01 2017-12-13
2018-01-31 2018-03-21 2018-05-02 2018-06-13 2018-08-01 2018-09-26 2018-11-08 2018-12-19
2019-01-30 2019-03-20 2019-05-01 2019-06-19 2019-07-31 2019-09-18 2019-10-30 2019-12-11
2020-01-29 2020-04-29 2020-06-10 2020-07-29 2020-09-16 2020-11-05 2020-12-16
2021-01-27 2021-03-17 2021-04-28 2021-06-16 2021-07-28 2021-09-22 2021-11-03 2021-12-15
2022-01-26 2022-03-16 2022-05-04 2022-06-15 2022-07-27 2022-09-21 2022-11-02 2022-12-14
2023-02-01 2023-03-22 2023-05-03 2023-06-14 2023-07-26 2023-09-20 2023-11-01 2023-12-13
2024-01-31 2024-03-20 2024-05-01 2024-06-12 2024-07-31 2024-09-18 2024-11-07 2024-12-18
2025-01-29 2025-03-19 2025-05-07 2025-06-18 2025-07-30 2025-09-17 2025-10-29 2025-12-10
2026-01-28 2026-03-18 2026-04-29 2026-06-17 2026-07-29 2026-09-16 2026-10-28 2026-12-09
""".split()
FD = pd.to_datetime(FOMC)

def daily(t, start):
    d = yf.download(t, start=start, auto_adjust=True, progress=False)
    if isinstance(d.columns, pd.MultiIndex): d.columns = d.columns.get_level_values(0)
    return d[["Open", "Close"]].dropna()

def tstat(x): return x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 2 else np.nan

def block(name, ev, rnd, unit, periods):
    """ev: Series of event returns (index=date); rnd: Series of the same window on all non-FOMC days."""
    out = [f"## {name}  ({unit})",
           f"  ALL       n={len(ev):3d} avg {ev.mean():+.3f} win {np.mean(ev > 0)*100:.0f}% t={tstat(ev):+.2f}  "
           f"| random day avg {rnd.mean():+.3f} (n={len(rnd)})"]
    ok = True
    for lo, hi in periods:
        e = ev[(ev.index >= lo) & (ev.index < hi)]
        if len(e) < 3: out.append(f"  {lo[:4]}-{hi[:4]}: no data"); ok = False; continue
        r = rnd[(rnd.index >= lo) & (rnd.index < hi)]
        out.append(f"  {lo[:4]}-{str(int(hi[:4])-1)}: n={len(e):3d} avg {e.mean():+.3f} win {np.mean(e > 0)*100:.0f}% "
                   f"t={tstat(e):+.2f} | random {r.mean():+.3f}")
        ok &= e.mean() > 0 and tstat(e) > 2
    return out, ok

P = [("1994-01-01", SPLIT), (SPLIT, "2027-01-01")]
lines = ["Scheduled FOMC days 1994-2026 (unscheduled excluded). Entry = close of the day before.",
         f"Costs: SPY {SPY_COST}%/RT, NQ {NQ_COST} pt/RT. Returns net of cost. 'random day' = same window on every non-FOMC day, net of cost.", ""]
verdicts = []

spy = daily("SPY", "1993-12-01")
for v, col in (("V1 close->close", "Close"), ("V2 close->open (overnight)", "Open")):
    r = (spy[col] / spy.Close.shift(1) - 1) * 100 - SPY_COST
    is_f = r.index.isin(FD)
    out, ok = block(f"SPY daily {v}", r[is_f].dropna(), r[~is_f].dropna(), "% per trade", P)
    lines += out + [f"  VERDICT positive & t>2 in BOTH periods: {'YES' if ok else 'NO'}", ""]
    verdicts.append(f"SPY {v[:2]}: {'YES' if ok else 'NO'}")

nq = daily("NQ=F", "2000-01-01")
for v, col in (("V1 close->close", "Close"), ("V2 close->open", "Open")):
    pts = nq[col] - nq.Close.shift(1) - NQ_COST
    is_f = pts.index.isin(FD)
    ev = pts[is_f].dropna()
    out, ok = block(f"NQ=F daily {v}", ev, pts[~is_f].dropna(), "NQ points per trade", P)
    extra = " NOTE: NQ=F daily 'open' is the 18:00 ET Globex open of the prior evening, so V2 is ~1 hour, not overnight." if "open" in v else ""
    lines += out + [f"  total $ per 1 MNQ: ${ev.sum()*MNQ:+,.0f}  (2000-10 ${ev[ev.index < SPLIT].sum()*MNQ:+,.0f}, "
                    f"2011-now ${ev[ev.index >= SPLIT].sum()*MNQ:+,.0f}).{extra}",
                    f"  VERDICT positive & t>2 in BOTH periods: {'YES' if ok else 'NO'} (NQ data starts 2000)", ""]
    verdicts.append(f"NQ {v[:2]}: {'YES' if ok else 'NO'}")

h = yf.download("SPY", period="730d", interval="1h", auto_adjust=True, progress=False)
if isinstance(h.columns, pd.MultiIndex): h.columns = h.columns.get_level_values(0)
h.index = h.index.tz_convert("America/New_York")
h = h.between_time("09:30", "15:59")
day_close = h.groupby(h.index.date).Close.last()
# price at 13:30 ET = close of the last bar ENDING at or before 13:30 (bars start 09:30 -> the 12:30 bar)
ends = (h.index + pd.Timedelta(hours=1)).strftime("%H:%M")
at1330 = h[ends <= "13:30"].groupby(lambda x: x.date()).Close.last()
r3 = ((at1330 / day_close.shift(1).reindex(at1330.index)) - 1).dropna() * 100 - SPY_COST
r3.index = pd.to_datetime(r3.index)
is_f = r3.index.isin(FD)
out, _ = block("SPY 1-hour V3 close(day before) -> 13:30 ET", r3[is_f], r3[~is_f], "% per trade",
               [("2024-01-01", "2027-01-01")])
lines += out + [f"  (only {r3.index[0].date()} to {r3.index[-1].date()}: ~2 years, no 1994-2010 period -> verdict NO by rule)", ""]
verdicts.append("SPY V3: NO (only 2 years)")
lines += ["VERDICTS: " + " | ".join(verdicts)]
txt = "\n".join(lines); print(txt); open(OUT, "w").write(txt + "\n")
