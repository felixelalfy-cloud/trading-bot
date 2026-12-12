"""Insider purchase CLUSTERS on all US listed names (small/mid caps included) (12 Dec 2026, worker). Follows m3_insider.md (large caps faded).
Rule fixed in advance: officer/director open-market buys (code P), price >= 5 USD; per issuer and filing day sum >= 100k USD;
cluster = >= 2 different insiders filed buys in the last 30 days (incl. today). One event per issuer per 30 days (first cluster day).
Entry at the close of the first trading day after the filing date; hold 20 / 60 trading days; excess vs IWM (small caps).
SURVIVORSHIP: yfinance has no prices for most delisted names -> the share of events without prices is reported per year;
delisted names are mostly losers, so results are biased UP. A FAIL here is a clear FAIL; a pass would need a bias check."""
import sys, numpy as np, pandas as pd, yfinance as yf
d = pd.read_csv('/tmp/claude-0/insider_buys.csv.gz', dtype=str)
for c in ['FILING_DATE', 'TRANS_DATE']: d[c] = pd.to_datetime(d[c], errors='coerce')
for c in ['TRANS_PRICEPERSHARE', 'value']: d[c] = pd.to_numeric(d[c], errors='coerce')
d['sym'] = d.ISSUERTRADINGSYMBOL.astype(str).str.upper().str.strip().str.replace('.', '-', regex=False)
d = d[d.RPTOWNER_RELATIONSHIP.fillna('').str.contains('Officer|Director') & (d.TRANS_PRICEPERSHARE >= 5) & d.sym.str.fullmatch(r'[A-Z\-]{1,6}')]
d = d[(d.FILING_DATE - d.TRANS_DATE).dt.days.between(0, 30)]
day = d.groupby(['sym', 'FILING_DATE']).agg(value=('value', 'sum')).reset_index()
ins = d[['sym', 'FILING_DATE', 'RPTOWNERCIK']].drop_duplicates().sort_values('FILING_DATE')
ev = []
for s, g in ins.groupby('sym'):
    dd = day[day.sym == s].set_index('FILING_DATE').value
    last = None
    for f in sorted(g.FILING_DATE.unique()):
        n = g[(g.FILING_DATE <= f) & (g.FILING_DATE > f - pd.Timedelta(days=30))].RPTOWNERCIK.nunique()
        if n >= 2 and dd.get(f, 0) >= 100_000 and (last is None or (f - last).days > 30):
            ev.append((s, f, n, dd.get(f))); last = f
ev = pd.DataFrame(ev, columns=['sym', 'fd', 'n30', 'value'])
syms = sorted(ev.sym.unique()); print('events', len(ev), 'names', len(syms), file=sys.stderr, flush=True)
frames = []
for i in range(0, len(syms), 400):
    x = yf.download(syms[i:i + 400], start='2005-12-01', end='2026-12-12', auto_adjust=True, progress=False, threads=True)['Close']
    frames.append(x); print('px', i, file=sys.stderr, flush=True)
px = pd.concat(frames, axis=1); b = yf.download(['IWM', 'SPY'], start='2005-12-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
idx = b.index; px = px.reindex(idx); out = []
for r in ev.itertuples():
    i = idx.searchsorted(r.fd, side='right'); has = r.sym in px and px[r.sym].iloc[max(i - 5, 0):i + 5].notna().any()
    row = dict(sym=r.sym, day=r.fd, has=has, n30=r.n30, value=r.value)
    if has:
        for H in (20, 60):
            if i + H < len(idx):
                a, z = px[r.sym].iloc[i], px[r.sym].iloc[i + H]
                if a > 0 and z > 0: row[f'ex{H}'] = (z / a - 1) - (b.IWM.iloc[i + H] / b.IWM.iloc[i] - 1)
    out.append(row)
t = pd.DataFrame(out); t['yr'] = t.day.dt.year; t['mon'] = t.day.dt.to_period('M')
print('## Price coverage by year (share of events with yfinance prices; missing = mostly delisted)')
print(t.groupby('yr').has.agg(['size', 'mean']).round(2).T.to_markdown())
rows = []
for H in (20, 60):
    for per, a, z in [('2006-15', 2006, 2015), ('2016-26', 2016, 2026)]:
        for g, f in [('all clusters', lambda x: x), ('>= 3 insiders', lambda x: x[x.n30 >= 3]), ('value >= 500k', lambda x: x[x.value >= 5e5])]:
            x = f(t[(t.yr >= a) & (t.yr <= z)]).dropna(subset=[f'ex{H}'])
            x = x.assign(ex=x[f'ex{H}'].clip(-0.9, 3))
            m = x.groupby('mon').ex.mean()
            rows.append(dict(hold=H, per=per, group=g, n=len(x), mean_pct=round(x.ex.mean() * 100, 2), med_pct=round(x.ex.median() * 100, 2),
                             hit=round((x.ex > 0).mean() * 100), t_month=round(m.mean() / m.std() * np.sqrt(len(m)), 2)))
print('\n## Excess vs IWM (winsorized -90%..+300%)'); print(pd.DataFrame(rows).to_markdown(index=False))
t.to_csv('/tmp/claude-0/insider_small_out.csv', index=False)
