"""NY Fed primary-dealer Treasury positions as a bond timing signal (12 Dec 2026, worker). Data: markets.newyorkfed.org API
(weekly, Wednesday as-of, published Thursday ~16:15 ET -> usable from Friday close), net Treasury coupon position total
(PDPOSGST-TOT, 2013+; split by series break handled by the API's default series) and long coupons > 21y (PDPOSGSC-G21C).
Idea: heavy dealer inventory has to be sold -> Treasuries weaker next week(s). Signal z = (position - 52w mean) / 52w sd and
the 4-week change. Forward: TLT / IEF Fri->Fri next week and next 4 weeks (non-overlapping). 2013-19 / 2020-26."""
import json, urllib.request, numpy as np, pandas as pd, yfinance as yf
def get(k):
    d = json.loads(urllib.request.urlopen(f"https://markets.newyorkfed.org/api/pd/get/{k}.json", timeout=60).read())['pd']['timeseries']
    s = pd.Series({pd.Timestamp(x['asofdate']): float(x['value']) for x in d if x['value'].replace('.', '', 1).lstrip('-').isdigit()}).sort_index()
    s.index = s.index + pd.Timedelta(days=2); return s
px = yf.download(['TLT', 'IEF'], start='2012-06-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
fri = px.resample('W-FRI').last().dropna(); rows = []
for k, lab in [('PDPOSGST-TOT', 'all coupons'), ('PDPOSGSC-G21C', 'coupons > 21y')]:
    s = get(k).reindex(fri.index, method='ffill')
    z = (s - s.rolling(52, min_periods=40).mean()) / s.rolling(52, min_periods=40).std(); ch4 = s.diff(4) / s.rolling(52, min_periods=40).std()
    for sig_name, sig in [('z level', z), ('4w change (sd units)', ch4)]:
        for sym in ['TLT', 'IEF']:
            for h in (1, 4):
                f = fri[sym].shift(-h) / fri[sym] - 1
                for per, a, b in [('2013-19', '2013', '2019'), ('2020-26', '2020', '2026')]:
                    x = pd.DataFrame({'s': sig, 'f': f}).loc[a:b].dropna().iloc[::h]
                    if len(x) < 30: continue
                    c = np.corrcoef(x.s, x.f)[0, 1]; t = c * np.sqrt((len(x) - 2) / (1 - c * c))
                    rows.append(dict(series=lab, signal=sig_name, sym=sym, h_w=h, per=per, n=len(x), corr=round(c, 3), t=round(t, 2)))
T = pd.DataFrame(rows); print(T.pivot_table(index=['series', 'signal', 'sym', 'h_w'], columns='per', values='t').to_markdown())
