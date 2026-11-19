# hq/news_brief.csv - format (read by the HQ "News & market" tab)
Written by: market watch (15:52, 17:52, 20:52 Berlin) and the night worker (01:17 Berlin). Simple English, short.
Neutral on politics and companies (Anthropic included). Practice ideas only, never "buy this stock with real money".

Columns: kind,rank,time_berlin,title,what,why,bull,bear,tickers,lean,changes_if,url,meaning,idea,confidence

kind = one of
- plan     2-3 rows: the game plan for Felix's NQ trading today (he trades MNQ 15:30-17:30 Berlin, ORB setup).
           title e.g. "Bias", "Avoid", "Best window". what = the plan in one line, why = the reason.
           Example: Bias | "Neutral until 16:00 Berlin; then trade only the ORB break that agrees with VWAP." | "Two big opposite forces (IPO + Fed)."
- summary  2 rows: "Big picture" (NQ day/week/month %, what it means) and "Today's schedule" (events with Berlin times).
- top      3-6 stories ranked by impact on NQ. Fill ALL of: what (what happened), why (why it matters for NQ),
           bull (strongest real argument prices go up), bear (strongest real argument prices go down),
           meaning (what it could mean for NQ TODAY, concrete: e.g. "first hour likely choppy; a break of 27,000 opens 26,800"),
           idea (what Claude would do / watch as a PRACTICE idea for Felix's MNQ eval or Trainer, with levels when possible,
                 e.g. "Wait for the 16:00 range; only take the ORB short if price is also below VWAP; skip longs into 20:00"),
           confidence (low / medium / high), tickers (space separated), lean (up / down / mixed),
           changes_if (what news or price would flip the view), url (https source or empty).
- watch    1-2 rows: next events (Berlin time).
time_berlin = when the story broke, "YYYY-MM-DD HH:MM". Keep older stories only while they still move markets.
