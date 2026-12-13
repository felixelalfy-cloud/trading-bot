"""13 Dec 2026 (worker run E): PEAD decision at 15:50 (engine) vs end of day (research), on recent real events with 5-min
consolidated bars (yfinance, last ~60 days). For each event: gap from the first 5-min bar open vs official daily open;
'held' = 15:45 bar close (price at ~15:50) > first-bar open vs daily close > daily open. Agreement of the full rule (surprise from file)."""
import os, numpy as np, pandas as pd, yfinance as yf
H = os.path.dirname(os.path.abspath(__file__))
E = pd.concat([pd.read_csv(os.path.join(H, f)) for f in ('pead_events.csv', 'pead_events_wide.csv')], ignore_index=True)
E['day'] = pd.to_datetime(E.day)
cut = pd.Timestamp.today().normalize() - pd.Timedelta(days=57)
E = E[E.day >= cut].drop_duplicates(['sym', 'day'])
rows = []
for s, g in E.groupby('sym'):
    try:
        b = yf.download(s, period='60d', interval='5m', auto_adjust=False, progress=False, prepost=False)
        d = yf.download(s, start=str((cut - pd.Timedelta(days=10)).date()), auto_adjust=False, progress=False)
        if not len(b) or not len(d): continue
        b.columns = b.columns.get_level_values(0); d.columns = d.columns.get_level_values(0)
        b.index = b.index.tz_convert('America/New_York')
    except Exception: continue
    for r in g.itertuples():
        x = b[b.index.normalize().tz_localize(None) == r.day]
        if len(x) < 70 or r.day not in d.index: continue
        i = d.index.get_loc(r.day); pc = float(d.Close.iloc[i - 1]); o = float(d.Open.iloc[i]); c = float(d.Close.iloc[i])
        o5 = float(x.Open.iloc[0]); p50 = float(x[x.index.time <= pd.Timestamp('15:45').time()].Close.iloc[-1])
        eod = (o / pc - 1 >= 0.05) and c > o and r.surprise > 0
        live = (o5 / pc - 1 >= 0.05) and p50 > o5 and r.surprise > 0
        rows.append(dict(sym=s, day=r.day.date(), gap_eod=(o / pc - 1) * 100, gap_5m=(o5 / pc - 1) * 100, held_eod=c > o, held_1550=p50 > o5,
                         eod=eod, live=live, ret_c_vs_1550=(c / p50 - 1) * 100))
R = pd.DataFrame(rows)
big = R[R.gap_eod.abs() >= 3]
out = ['# PEAD 15:50 decision vs end-of-day rule, real events of the last ~57 days (5-min consolidated bars)\n',
       f'Events {len(R)} (from {R.day.min()} to {R.day.max()}); rule fires EOD {int(R.eod.sum())}, at 15:50 {int(R.live.sum())}, both {int((R.eod & R.live).sum())}.\n',
       f'Gap first-5m-open vs official open: mean |diff| {(R.gap_5m - R.gap_eod).abs().mean():.2f} pp, median {(R.gap_5m - R.gap_eod).abs().median():.2f} pp; same side of 5%: {((R.gap_5m >= 5) == (R.gap_eod >= 5)).mean():.1%}.\n',
       f'Held agreement (15:50 vs close, |gap| >= 3% events, n {len(big)}): {(big.held_eod == big.held_1550).mean():.1%}. Full-rule agreement: {(R.eod == R.live).mean():.1%}.\n',
       f'Close vs 15:50 price on rule-fired (15:50) events: mean {R[R.live].ret_c_vs_1550.mean():+.2f}% (n {int(R.live.sum())}).\n',
       '## Disagreements\n', R[R.eod != R.live].round(2).to_markdown(index=False) if (R.eod != R.live).any() else 'None.']
txt = '\n'.join(out); print(txt); open(os.path.join(H, 'pead_1550.md'), 'w').write(txt + '\n')
