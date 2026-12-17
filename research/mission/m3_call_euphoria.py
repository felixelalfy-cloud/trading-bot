"""Retail call euphoria (17 Dec 2026, run H; NEW data: Cboe daily market statistics JSON, 2019-10..2026-12): equity-option CALL volume
and ETP put/call. Rule fixed in advance: z = (5d mean of equity call volume - 252d mean) / 252d sd. High z (call frenzy) ->
weaker QQQ next 5d / 20d? (non-overlapping blocks). Also equity call/put volume ratio. Halves 2020-22 / 2023-26 (short data -> need t >= 2 both)."""
import os, numpy as np, pandas as pd, yfinance as yf, requests
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
cache = os.path.join(HERE, 'cboe_daily_volumes.csv')
have = pd.read_csv(cache, index_col=0, parse_dates=True) if os.path.exists(cache) else pd.DataFrame()
days = [d for d in pd.bdate_range('2019-10-01', '2026-12-16') if d not in have.index]
def one(d):
    try:
        r = requests.get(f'https://cdn.cboe.com/data/us/options/market_statistics/daily/{d:%Y-%m-%d}_daily_options', timeout=30)
        if r.status_code != 200: return None
        j = r.json(); eq = {x['name']: x for x in j.get('EQUITY OPTIONS', [])}.get('VOLUME')
        etp = {x['name']: x for x in j.get('EXCHANGE TRADED PRODUCTS', [])}.get('VOLUME')
        if not eq: return None
        return dict(d=d, eq_call=eq['call'], eq_put=eq['put'], etp_call=etp['call'] if etp else np.nan, etp_put=etp['put'] if etp else np.nan)
    except Exception: return None
with ThreadPoolExecutor(8) as ex: got = [x for x in ex.map(one, days) if x]
if got: have = pd.concat([have, pd.DataFrame(got).set_index('d')]).sort_index()
have = have[~have.index.duplicated()]; have.to_csv(cache)
V = have.astype(float)
q = yf.download('QQQ', start='2019-01-01', auto_adjust=True, progress=False)['Close'].squeeze()
def z(s):
    s = s.reindex(q.index).ffill(limit=3); return (s.rolling(5).mean() - s.rolling(252, min_periods=200).mean()) / s.rolling(252, min_periods=200).std()
sig = {'equity call volume': z(np.log(V.eq_call)), 'equity call/put': z(V.eq_call / V.eq_put), 'ETP put/call': z(V.etp_put / V.etp_call)}
out = ['# Retail call euphoria / ETP hedging (17 Dec 2026, run H)\n', f'{len(V)} days of Cboe daily volumes. corr of z with next-h QQQ return (non-overlapping), t.\n',
       '| signal | h | half | n | corr | t | fwd z>1 % | rest % |', '|---|---|---|---|---|---|---|---|']
for name, s in sig.items():
    for h in (5, 20):
        f = q.shift(-h) / q - 1
        for lo, hi in [('2020', '2022'), ('2023', '2026')]:
            x = pd.DataFrame({'z': s, 'f': f}).loc[lo:hi].dropna().iloc[::h]
            c = np.corrcoef(x.z, x.f)[0, 1]; t = c * np.sqrt((len(x) - 2) / (1 - c * c))
            out.append(f'| {name} | {h} | {lo}-{hi} | {len(x)} | {c:+.3f} | {t:+.2f} | {x[x.z>1].f.mean()*100:+.2f} | {x[x.z<=1].f.mean()*100:+.2f} |')
open(os.path.join(HERE, 'm3_call_euphoria.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
