"""M4 baseline: what should the 50k paper engine do? Full portfolio backtest of the LIVE config (MRD 1/3 x QQQ/SMH/XLK,
GLD TOM 0.33, PEAD 10% max 5 hold 40d on the 107 names, ROT 0.5 TLT/IAU 126d), 2006-2026, costs 0.03%/side (PEAD 0.05%).
Output: per-period stats, per-year table, and the forward-test yardsticks (weekly / monthly / 3-month return ranges) so a
few weeks of paper results can be judged. Note PEAD on the 107 names is in-sample-ish (expect less: pead_wide.md)."""
import json, numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats, alpha
cfg = json.load(open('../brute/live_tomorrow.json')); P = {s['id']: s for s in cfg['strategies']}
C = pd.read_pickle('/tmp/claude-0/rev_px.pkl')
ex = yf.download(['SMH', 'XLK', 'TLT', 'GLD', 'IAU'], start='2003-01-01', auto_adjust=True, progress=False)
C = C.join(ex['Close'][[c for c in ex['Close'].columns if c not in C.columns]], how='left')
H, L = ex['High'], ex['Low']
qd = yf.download('QQQ', start='2003-01-01', auto_adjust=True, progress=False); qd.columns = qd.columns.get_level_values(0)
H['QQQ'], L['QQQ'] = qd['High'], qd['Low']
R = C.pct_change(); idx = C.index; COST = 0.0003
legs = []
for s in ['QQQ', 'SMH', 'XLK']:
    c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]).replace(0, np.nan)
    pos = ((ibs < 0.3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float).shift(1).fillna(0)
    legs.append(pos * R[s] - pos.diff().abs().fillna(0) * COST)
mrd = pd.concat(legs, axis=1).mean(axis=1)
last = pd.Series(idx, index=idx).groupby(idx.to_period('M')).transform('max') == idx
tpos = pd.Series(0.0, index=idx)
for i in np.where(last)[0]: tpos.iloc[i+1:i+4] = 1.0
tom = P['tom']['p']['w'] * (tpos * R['GLD'] - tpos.diff().abs().fillna(0) * COST)
mom = C[['TLT', 'IAU']] / C[['TLT', 'IAU']].shift(126) - 1
tgt = pd.DataFrame(np.nan, index=idx, columns=['TLT', 'IAU'])
for d in idx[last]:
    m = mom.loc[d].dropna(); m = m[m > 0]; row = {'TLT': 0.0, 'IAU': 0.0}
    if len(m): row[m.idxmax()] = 1.0
    tgt.loc[d] = pd.Series(row)
W = tgt.ffill().fillna(0).shift(1).fillna(0)
rot = P['rot']['p']['w'] * ((W * R[['TLT', 'IAU']]).sum(axis=1) - W.diff().abs().sum(axis=1).fillna(0) * COST)
# PEAD: events of the live rule, enter at reaction-day close, hold 40 trading days, 10% each, max 5 open
E = pd.read_csv('pead_events.csv', parse_dates=['day']); E = E[(E.gap >= 5) & E.held & (E.surprise > 0)].sort_values('day')
pp = P['pead']['p']; pead = pd.Series(0.0, index=idx); open_ = []; pos_of = {d: i for i, d in enumerate(idx)}
evd = E.groupby('day')['sym'].apply(list).to_dict()
for i, d in enumerate(idx):
    r = 0.0; keep = []
    for p in open_:
        x = R.at[d, p['s']] if p['s'] in R.columns else 0.0
        r += pp['w'] * (x if np.isfinite(x) else 0.0)
        if i - p['i'] >= pp['hold']: r -= pp['w'] * 0.0005
        else: keep.append(p)
    open_ = keep
    for s in evd.get(d, []):
        if len(open_) < pp['max_open'] and s in C.columns and not any(p['s'] == s for p in open_):
            open_.append(dict(s=s, i=i)); r -= pp['w'] * 0.0005
    pead.iloc[i] = r
eng = (mrd + tom + pead + rot).loc['2006':]
q = R['QQQ'].loc['2006':]
rows = []
for nm, x in [('ENGINE (all 4 sleeves)', eng), ('MRD', mrd), ('TOM', tom), ('PEAD', pead), ('ROT', rot), ('QQQ', R['QQQ'])]:
    for per, a, b in [('2006-15', '2006', '2015'), ('2016-26', '2016', '2026'), ('2006-26', '2006', '2026')]:
        y = x.loc[a:b]; rows.append(dict(name=nm, period=per, **stats(y), **alpha(y, R['QQQ'].loc[a:b])))
yr = pd.DataFrame({k: v.loc['2006':].groupby(v.loc['2006':].index.year).apply(lambda z: (1 + z).prod() - 1) * 100
                   for k, v in [('engine', eng), ('QQQ', q)]}).round(1)
def rng(x, n):
    g = (1 + x).rolling(n).apply(np.prod, raw=True) - 1
    return f"p10 {g.quantile(.1)*100:+.1f}%, median {g.median()*100:+.1f}%, p90 {g.quantile(.9)*100:+.1f}%, worst {g.min()*100:+.1f}%"
e = eng.loc['2016':]
md = ["# M4 yardstick: backtest of the LIVE paper config (MRD + GLD TOM + PEAD + ROT)\n",
      pd.DataFrame(rows).to_markdown(index=False), "\n## Per year %\n", yr.T.to_markdown(),
      "\n## Forward-test yardsticks (2016-26 daily data, rolling windows)\n",
      f"- 1 week (5d): {rng(e, 5)}", f"- 1 month (21d): {rng(e, 21)}", f"- 3 months (63d): {rng(e, 63)}",
      f"- Days invested in any sleeve: {((mrd != 0) | (tom != 0) | (pead != 0) | (rot != 0)).loc['2016':].mean()*100:.0f}%",
      "\nPEAD here uses the 107 names it was built on -> its part is optimistic (unseen names: ~1/3 of the edge)."]
open('m4_engine_expect.md', 'w').write("\n".join(md)); print("\n".join(md))
