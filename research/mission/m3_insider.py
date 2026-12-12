"""Insider open-market PURCHASES (SEC Form 4, code P) as a long signal on large caps (12 Dec 2026, worker).
Data: SEC Insider Transactions Data Sets 2006q1-2026q1 (insider_fetch.py -> insider_buys.csv.gz, not committed: 16 MB).
Universe: the 346 PEAD names (live config) + pead_third_lc_names.txt (unseen large caps); survivors -> some upward bias.
Rule fixed in advance: officer/director buys, price >= 2 USD, summed per issuer per filing date, value >= 50k USD.
Entry at the close of the first trading day AFTER the filing date (filings often come after the close), hold 20 / 60 trading days.
Excess return vs SPY. 'cluster' = >= 2 different insiders buying within the last 30 days (incl. this one).
Periods 2006-15 / 2016-26. Pass = mean excess > 0 with t >= 2 in both (clustered by month), and > costs."""
import json, sys, numpy as np, pandas as pd, yfinance as yf
cfg = json.load(open('../brute/live_tomorrow.json'))
U = sorted(set([x for st in cfg['strategies'] if st['kind'] == 'pead' for x in st['symbols']] + open('pead_third_lc_names.txt').read().split()))
d = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/insider_buys.csv.gz', parse_dates=['FILING_DATE', 'TRANS_DATE'], dtype={'ISSUERTRADINGSYMBOL': str, 'RPTOWNERCIK': str})
for c in ['FILING_DATE', 'TRANS_DATE']: d[c] = pd.to_datetime(d[c], errors='coerce')
for c in ['TRANS_PRICEPERSHARE', 'value']: d[c] = pd.to_numeric(d[c], errors='coerce')
d['sym'] = d.ISSUERTRADINGSYMBOL.astype(str).str.upper().str.strip().str.replace('.', '-', regex=False)
rel = d.RPTOWNER_RELATIONSHIP.fillna('')
d = d[rel.str.contains('Officer|Director') & (d.TRANS_PRICEPERSHARE >= 2) & d.sym.isin(U) & d.value.notna()]
d = d[(d.FILING_DATE - d.TRANS_DATE).dt.days.between(0, 30)]
ev = d.groupby(['sym', 'FILING_DATE']).agg(value=('value', 'sum'), n_ins=('RPTOWNERCIK', 'nunique'),
                                          ceo=('RPTOWNER_TITLE', lambda x: x.fillna('').str.contains('CEO|Chief Executive|CFO|Chief Financial', case=False).any())).reset_index()
ev = ev[ev.value >= 50_000]
# cluster: distinct insiders in the 30 days up to this filing
allb = d[['sym', 'FILING_DATE', 'RPTOWNERCIK']].drop_duplicates()
def clus(r):
    x = allb[(allb.sym == r.sym) & (allb.FILING_DATE <= r.FILING_DATE) & (allb.FILING_DATE > r.FILING_DATE - pd.Timedelta(days=30))]
    return x.RPTOWNERCIK.nunique()
ev['n30'] = ev.apply(clus, axis=1)
syms = sorted(ev.sym.unique())
print('events', len(ev), 'names', len(syms), file=sys.stderr)
px = yf.download(syms + ['SPY'], start='2005-12-01', end='2026-12-12', auto_adjust=True, progress=False, threads=True)['Close']
idx = px.index; out = []
for r in ev.itertuples():
    if r.sym not in px or px[r.sym].dropna().empty: continue
    i = idx.searchsorted(r.FILING_DATE, side='right')          # first trading day after filing
    for H in (20, 60):
        if i + H >= len(idx): continue
        a, b = px[r.sym].iloc[i], px[r.sym].iloc[i + H]; sa, sb = px['SPY'].iloc[i], px['SPY'].iloc[i + H]
        if not (a > 0 and b > 0): continue
        out.append(dict(sym=r.sym, day=idx[i], H=H, ex=(b / a - 1) - (sb / sa - 1), value=r.value, n30=r.n30, ceo=r.ceo))
t = pd.DataFrame(out); t['per'] = np.where(t.day.dt.year <= 2015, '2006-15', '2016-26'); t['mon'] = t.day.dt.to_period('M')
def stat(x):
    m = x.groupby('mon').ex.mean()                                # month-clustered t
    return pd.Series(dict(n=len(x), months=len(m), mean_pct=round(x.ex.mean() * 100, 2), med_pct=round(x.ex.median() * 100, 2),
                          hit=round((x.ex > 0).mean() * 100), t_month=round(m.mean() / m.std() * np.sqrt(len(m)), 2) if len(m) > 2 else np.nan))
rows = []
for H in (20, 60):
    for g, f in [('all', lambda x: x), ('cluster (>=2 insiders/30d)', lambda x: x[x.n30 >= 2]), ('CEO/CFO buy', lambda x: x[x.ceo]),
                 ('value >= 500k', lambda x: x[x.value >= 500_000])]:
        for per in ['2006-15', '2016-26']:
            x = f(t[(t.H == H) & (t.per == per)])
            if len(x) >= 5: rows.append(dict(hold=H, group=g, per=per, **stat(x)))
print(pd.DataFrame(rows).to_markdown(index=False))
t.to_csv('/tmp/claude-0/insider_events_out.csv', index=False)
