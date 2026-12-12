"""12 Dec 2026 (worker): live code = backtest check for the auct sleeve. Run the engine's own auct_window + roll logic
(tools/bf_live.py) day by day over the real trading days 2009-Nov 2026 with all historical 30y auction dates, and compare the
days the short is held (over the return of day t) with the backtest window (return days -4..0 of each auction)."""
import os, sys, pandas as pd, yfinance as yf
sys.path.insert(0, '../../tools'); os.environ.setdefault('ALPACA_KEY', 'x'); os.environ.setdefault('ALPACA_SECRET', 'y'); os.environ['BF_DRY'] = 'true'
import bf_live
idx = yf.download('TLT', start='2009-01-01', end='2026-12-01', progress=False)['Close'].index
td = [d.date() for d in idx]
A = sorted(d.date() for d in pd.to_datetime(pd.read_csv('auction_dates_30y.csv').date) if d.date() >= td[0])
e = bf_live.Engine.__new__(bf_live.Engine)
held_engine = {}; pos = None   # pos = exit date while short
for k, t in enumerate(td):
    held_engine[t] = pos is not None          # short held over today's return (opened at a previous close)
    if pos is not None and t >= pos:          # tom_exits at 15:50
        go, a, _ = e.auct_window(t, td, A)
        pos = a if (go and a > pos) else None
    if pos is None:                           # s_auct
        go, a, late = e.auct_window(t, td, A)
        if go and not late: pos = a           # no missed days in this replay -> no catch-up needed
bt = {t: False for t in td}
for a in A:
    if a in td:
        i = td.index(a)
        for j in range(max(0, i - 4), i + 1): bt[td[j]] = True
s1, s2 = pd.Series(held_engine), pd.Series(bt)
mis = (s1 != s2)
txt = (f"# auct live code vs backtest (12 Dec 2026)\n\nDays {len(td)} (2009 - Nov 2026), auctions {len([a for a in A if a in td])}.\n"
       f"Held days engine {int(s1.sum())}, backtest {int(s2.sum())}, mismatching days {int(mis.sum())}.\n")
if mis.any(): txt += "\nFirst mismatches:\n\n" + pd.DataFrame({'engine': s1[mis], 'backtest': s2[mis]}).head(20).to_markdown() + "\n"
print(txt); open('m3_auct_livecheck.md', 'w').write(txt)
