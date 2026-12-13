"""13 Dec 2026 (worker run E): net share issuance / buyback anomaly (Pontiff-Woodgate) on the 346 PEAD names. NEW data:
yfinance get_shares_full (daily share counts, 2015-26) split-adjusted with Ticker.splits. Rule fixed in advance:
month-end, 12-month log change in shares (robust: median of the last 15 observations at each date, lagged 1 month for
reporting delay); long the 10% with the LOWEST issuance (biggest buybacks), equal weight, monthly, 0.05%/side on turnover.
Compare with the equal-weight universe (same survivor bias on both sides) and the top-10% issuers. Halves 2017-21 / 2022-26.
Pass: low-decile minus EW excess t >= 2 in both halves."""
import json, os, time, numpy as np, pandas as pd, yfinance as yf
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__))
cfg = json.load(open(os.path.join(H, '..', 'brute', 'live_tomorrow.json')))
syms = [s for st in cfg['strategies'] if st['kind'] == 'pead' for s in st['symbols']]
cache = os.path.join(H, 'shares_monthly.csv.gz')
if os.path.exists(cache):
    SH = pd.read_csv(cache, index_col=0, parse_dates=True)
else:
    me = pd.date_range('2015-12-31', '2026-11-30', freq='ME')
    def one(s):
        for k in range(3):
            try:
                t = yf.Ticker(s); x = t.get_shares_full(start='2015-01-01')
                if x is None or not len(x): raise ValueError('empty')
                x = x[~x.index.duplicated(keep='last')]; x.index = x.index.tz_localize(None)
                sp = t.splits
                if sp is not None and len(sp):
                    sp.index = sp.index.tz_localize(None)
                    for d, r in sp.items():          # adjust counts BEFORE each split up to today's basis
                        if r and r > 0: x[x.index < d] = x[x.index < d] * r
                med = x.rolling(15, min_periods=5).median()
                return s, med.reindex(me, method='ffill')
            except Exception: time.sleep(1 + k)
        return s, None
    with ThreadPoolExecutor(6) as ex: res = list(ex.map(one, syms))
    SH = pd.DataFrame({s: v for s, v in res if v is not None})
    SH.to_csv(cache)
print('names with share data', SH.shape[1])
px = yf.download(sorted(SH.columns), start='2015-12-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
M = px.resample('ME').last().reindex(SH.index)
R = M.pct_change().shift(-1)                      # next month's return
iss = np.log(SH / SH.shift(12)).shift(1)          # 12m issuance, 1-month reporting lag
iss = iss.where(iss.abs() < 1.0)                  # drop absurd jumps (mergers / data errors)
rows = []
prev = {}
for d in SH.index:
    x = iss.loc[d].dropna(); r = R.loc[d]
    x = x[r.reindex(x.index).notna()]
    if len(x) < 100 or pd.isna(r).all(): continue
    lo = x.nsmallest(len(x) // 10).index; hi = x.nlargest(len(x) // 10).index
    w = pd.Series(1 / len(lo), lo); turn = (w.subtract(prev.get('lo', pd.Series(dtype=float)), fill_value=0).abs().sum())
    prev['lo'] = w
    rows.append(dict(d=d, lo=r[lo].mean() - turn * 0.0005, hi=r[hi].mean(), ew=r[x.index].mean(), lo_iss=x[lo].mean(), hi_iss=x[hi].mean()))
T = pd.DataFrame(rows).set_index('d')
def st(s):
    s = s.dropna(); return s.mean() * 12 * 100, s.mean() / s.std() * np.sqrt(12) if s.std() > 0 else np.nan, s.mean() / (s.std() / np.sqrt(len(s)))
out = ['# Net share issuance (buyback) anomaly, 346 PEAD names, yfinance share counts\n',
       f'Months {T.index.min().date()}..{T.index.max().date()}; avg 12m issuance low decile {T.lo_iss.mean()*100:+.1f}%, high decile {T.hi_iss.mean()*100:+.1f}%.\n',
       '| half | low-iss %/yr | EW %/yr | high-iss %/yr | low-EW %/yr | Sharpe(low-EW) | t(low-EW) | low-high t |', '|---|---|---|---|---|---|---|---|']
for nm, a, b in (('2017-21', '2016-12-31', '2021-12-31'), ('2022-26', '2022-01-01', '2026-12-31'), ('all', '2016-12-31', '2026-12-31')):
    g = T[a:b]
    if not len(g): continue
    lw = st(g.lo - g.ew); lh = st(g.lo - g.hi)
    out.append(f'| {nm} | {st(g.lo)[0]:.1f} | {st(g.ew)[0]:.1f} | {st(g.hi)[0]:.1f} | {lw[0]:+.1f} | {lw[1]:.2f} | {lw[2]:.2f} | {lh[2]:.2f} |')
txt = '\n'.join(out); print(txt); open(os.path.join(H, 'm3_net_issuance.md'), 'w').write(txt + '\n')
