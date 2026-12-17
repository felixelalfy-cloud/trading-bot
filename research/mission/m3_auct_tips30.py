"""auct sleeve: are the 30y TIPS auction windows worth keeping? (17 Dec 2026, run H; open item 'TIPS 30y flat since 2016').
Short TLT days -4..0 of each auction; split nominal 30y bond auctions vs 30y TIPS auctions (fiscaldata auctions_query)."""
import os, json, subprocess, numpy as np, pandas as pd, yfinance as yf
HERE = os.path.dirname(os.path.abspath(__file__))
url = ("https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query?"
       "filter=security_type:in:(Bond,TIPS),auction_date:gte:2005-01-01&fields=auction_date,security_type,security_term,original_security_term,inflation_index_security&page[size]=1000")
rows, page = [], 1
while True:
    d = json.loads(subprocess.run(['curl', '-sg', url + f'&page[number]={page}'], capture_output=True, text=True, timeout=60).stdout)
    rows += d['data']
    if page >= d['meta']['total-pages']: break
    page += 1
A = pd.DataFrame(rows)
term = A.original_security_term.fillna('') + ' ' + A.security_term.fillna('')
A = A[term.str.contains('30-Year|29-Year')]
A['d'] = pd.to_datetime(A.auction_date); A['tips'] = A.inflation_index_security.eq('Yes') | A.security_type.eq('TIPS')
live = set(pd.to_datetime(pd.read_csv(os.path.join(HERE, 'auction_dates_30y.csv'))['date']))
c = yf.download('TLT', start='2004-12-01', auto_adjust=True, progress=False)['Close'].squeeze(); r = c.pct_change().dropna()
def short(a):
    i = r.index.searchsorted(a)
    if i >= len(r) or r.index[i] != a or i < 5: return np.nan
    return -((1 + r.iloc[i - 4:i + 1]).prod() - 1)
A['pnl'] = [short(a) for a in A.d]; A = A.dropna(subset=['pnl']).drop_duplicates('d')
tt = lambda x: x.mean() / x.std() * np.sqrt(len(x))
out = ['# auct: nominal 30y vs 30y TIPS auction windows (17 Dec 2026, run H)\n', f'{A.tips.sum()} TIPS / {(~A.tips).sum()} nominal 30y auctions; {A.d.isin(live).mean()*100:.0f}% of them are in the live date list.\n',
       '| type | period | n | mean bp | t | up % |', '|---|---|---|---|---|---|']
for k, g in [('nominal', A[~A.tips]), ('TIPS 30y', A[A.tips])]:
    for lo, hi in [('2006', '2015'), ('2016', '2026'), ('2021', '2026')]:
        s = g.set_index('d').pnl.loc[lo:hi]
        if len(s) > 2: out.append(f'| {k} | {lo}-{hi} | {len(s)} | {s.mean()*1e4:+.0f} | {tt(s):+.2f} | {(s>0).mean()*100:.0f} |')
out.append('\nTIPS windows since 2021: ' + ', '.join(f'{d:%Y-%m-%d} {v*1e4:+.0f}' for d, v in A[A.tips].set_index('d').pnl.loc['2021':].items()))
open(os.path.join(HERE, 'm3_auct_tips30.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
