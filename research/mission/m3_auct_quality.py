"""30y auction QUALITY as a signal (17 Dec 2026, run H). fiscaldata auctions_query: bid-to-cover and primary-dealer take-up of
every 30y bond auction (new + reopenings, TIPS excluded), 2003-2026.
H1 (sizing of the live auct sleeve): after a WEAK previous auction (dealer share above / bid-to-cover below its trailing 8-auction
median), is the next pre-auction window (short TLT days -4..0) stronger?
H2 (new trade): after a weak auction, does TLT keep falling on days +1..+3 (short), or rebound (long)?
Pass = same sign, |t| >= 2 in both halves (2003-14 / 2015-26)."""
import os, json, subprocess, numpy as np, pandas as pd, yfinance as yf
HERE = os.path.dirname(os.path.abspath(__file__))
rows, page = [], 1
while True:
    url = ("https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query?"
           "filter=security_type:eq:Bond,auction_date:gte:2002-01-01&fields=auction_date,security_term,original_security_term,"
           f"bid_to_cover_ratio,primary_dealer_accepted,total_accepted,inflation_index_security&page[size]=1000&page[number]={page}")
    d = json.loads(subprocess.run(['curl', '-sg', url], capture_output=True, text=True, timeout=60).stdout)
    rows += d['data']
    if page >= d['meta']['total-pages']: break
    page += 1
A = pd.DataFrame(rows)
A = A[(A.inflation_index_security != 'Yes') & (A.original_security_term.str.startswith('30') | A.security_term.str.startswith('30') | A.security_term.str.startswith('29'))]
A['d'] = pd.to_datetime(A.auction_date)
for c in ['bid_to_cover_ratio', 'primary_dealer_accepted', 'total_accepted']: A[c] = pd.to_numeric(A[c], errors='coerce')
A['dealer'] = A.primary_dealer_accepted / A.total_accepted
A = A.dropna(subset=['bid_to_cover_ratio', 'dealer']).sort_values('d').drop_duplicates('d').set_index('d')
A['weak_btc'] = A.bid_to_cover_ratio < A.bid_to_cover_ratio.shift(1).rolling(8, min_periods=6).median()
A['weak_dlr'] = A.dealer > A.dealer.shift(1).rolling(8, min_periods=6).median()
A = A.iloc[6:]
A[['bid_to_cover_ratio', 'dealer', 'weak_btc', 'weak_dlr']].to_csv(os.path.join(HERE, 'auctions_30y_quality.csv'))
c = yf.download('TLT', start='2002-08-01', auto_adjust=True, progress=False)['Close'].squeeze(); r = c.pct_change().dropna()
def seg(a, k0, k1):
    i = r.index.searchsorted(a)
    if i >= len(r) or r.index[i] != a or i + k1 >= len(r) or i + k0 < 1: return np.nan
    return (1 + r.iloc[i + k0:i + k1 + 1]).prod() - 1
A['pre_short'] = [-seg(a, -4, 0) for a in A.index]          # this auction's own pre-window (short P&L)
A['post'] = [seg(a, 1, 3) for a in A.index]                  # TLT days +1..+3 after this auction
A['next_pre_short'] = A.pre_short.shift(-1)                  # next auction's pre-window, known-in-advance split
tt = lambda a, b: (a.mean() - b.mean()) / np.sqrt(a.var() / len(a) + b.var() / len(b))
out = ['# 30y auction quality as a signal (17 Dec 2026, run H)\n', f'{len(A)} 30y bond auctions with data (TIPS out). weak = bid-to-cover below / dealer share above trailing 8-auction median. bp of TLT.\n',
       '| test | split | half | n weak/strong | weak bp | strong bp | t |', '|---|---|---|---|---|---|---|']
res = {}
for test, col in [('H1 next pre-window short', 'next_pre_short'), ('H2 TLT days +1..+3', 'post')]:
    for split in ['weak_btc', 'weak_dlr']:
        for lo, hi in [('2003', '2014'), ('2015', '2026')]:
            s = A.loc[lo:hi].dropna(subset=[col]); a = s[s[split]][col]; b = s[~s[split]][col]
            t = tt(a, b); res.setdefault((test, split), []).append(t)
            out.append(f'| {test} | {split} | {lo}-{hi} | {len(a)}/{len(b)} | {a.mean()*1e4:+.0f} | {b.mean()*1e4:+.0f} | {t:+.2f} |')
out.append('\nVerdict:')
for k, (t1, t2) in res.items():
    v = 'PASS-candidate' if np.sign(t1) == np.sign(t2) and min(abs(t1), abs(t2)) >= 2 else ('watch' if np.sign(t1) == np.sign(t2) and min(abs(t1), abs(t2)) >= 1.2 else 'FAIL')
    out.append(f'- {k[0]} by {k[1]}: {v} (t {t1:+.2f}/{t2:+.2f})')
out.append(f'\nLatest auctions: ' + ', '.join(f"{d:%Y-%m-%d} btc {x.bid_to_cover_ratio:.2f} dealer {x.dealer*100:.0f}%" for d, x in A.tail(4).iterrows()))
open(os.path.join(HERE, 'm3_auct_quality.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
