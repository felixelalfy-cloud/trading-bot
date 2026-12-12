"""13 Dec 2026 (worker): does the 30y pre-auction concession depend on auction type/size? fiscaldata auctions_query (30-Year
original term: nominal bonds + TIPS, new issues + reopenings, with offering amount). Window = DGS30 change close day -5 ->
auction-day close (as auct sleeve). Splits: new issue vs reopening, nominal vs TIPS, offering above vs below its trailing
12-auction median. Periods 2006-15 / 2016-26. A split only matters if it holds in BOTH periods."""
import requests, pandas as pd, numpy as np
U = 'https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query'
r = requests.get(U, params={'filter': 'original_security_term:eq:30-Year,auction_date:gte:2005-01-01', 'page[size]': 10000,
     'fields': 'auction_date,security_type,security_term,reopening,inflation_index_security,offering_amt,bid_to_cover_ratio'}, timeout=60).json()['data']
A = pd.DataFrame(r); A['auction_date'] = pd.to_datetime(A.auction_date); A['offering_amt'] = pd.to_numeric(A.offering_amt, errors='coerce')
A = A.sort_values('auction_date').drop_duplicates('auction_date'); A.to_csv('auctions_30y_sizes.csv', index=False)
y = pd.to_numeric(pd.read_csv('fred_DGS30.csv', index_col=0, parse_dates=True).iloc[:, 0], errors='coerce').dropna()
idx = y.index; rows = []
for _, a in A.iterrows():
    i = idx.searchsorted(a.auction_date)
    if i >= len(idx) or idx[i] != a.auction_date or i < 5: continue
    rows.append(dict(dt=a.auction_date, dy=(y.iloc[i] - y.iloc[i - 5]) * 100, reopen=a.reopening == 'Yes', tips=a.inflation_index_security == 'Yes', amt=a.offering_amt))
W = pd.DataFrame(rows).set_index('dt')
W['amt_rel'] = W.amt / W.groupby('tips').amt.transform(lambda s: s.rolling(12, min_periods=4).median().shift(1))
W['big'] = W.amt_rel > 1.0
out = []
def t(x): return round(x.mean() / x.std() * np.sqrt(len(x)), 2) if len(x) > 2 else np.nan
for a, b in [('2006', '2015'), ('2016', '2026')]:
    w = W.loc[a:b]
    for name, m in [('all', w.index == w.index), ('nominal', ~w.tips), ('tips', w.tips), ('new issue (nominal)', ~w.tips & ~w.reopen),
                    ('reopening (nominal)', ~w.tips & w.reopen), ('size > trailing median', w.big), ('size <= trailing median', ~w.big & w.amt_rel.notna())]:
        x = w[m].dy; out.append(dict(period=f'{a}-{b}', group=name, n=len(x), mean_bp=round(x.mean(), 2), t=t(x)))
D = pd.DataFrame(out); print(D.to_string())
open('m3_auction_size.md', 'w').write("# 30y pre-auction window by auction type / size (13 Dec 2026)\n\nDGS30 change day -5 -> auction close (bp).\n\n" + D.to_markdown(index=False) + "\n")
