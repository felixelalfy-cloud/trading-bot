"""13 Dec 2026 (worker): fetch CFTC Traders in Financial Futures (futures only, Socrata gpe5-46if) for ES, NQ, 10Y, Bond, Ultra Bond."""
import requests, pandas as pd
CODES = {'ES': '13874A', 'NQ': '209742', 'TY': '043602', 'US': '020601', 'UB': '020604'}
F = 'report_date_as_yyyy_mm_dd,cftc_contract_market_code,open_interest_all,lev_money_positions_long,lev_money_positions_short,asset_mgr_positions_long,asset_mgr_positions_short,dealer_positions_long_all,dealer_positions_short_all'
out = []
for k, c in CODES.items():
    r = requests.get('https://publicreporting.cftc.gov/resource/gpe5-46if.json', params={'cftc_contract_market_code': c, '$limit': 5000, '$order': 'report_date_as_yyyy_mm_dd'}, timeout=60)
    d = pd.DataFrame(r.json()); d['mkt'] = k; out.append(d); print(k, len(d), d.columns[:6].tolist() if len(d) else '')
D = pd.concat(out); D.to_csv('cot_tff.csv', index=False); print(D.columns.tolist())
