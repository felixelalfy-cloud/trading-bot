"""Return seasonality across assets (Keloharju-Linnainmaa-Nyberg 2016) - 13 Dec 2026, worker.
Universe fixed in advance: 18 country ETFs (1996+), 9 sector SPDRs (1999+), TLT/IEF (2002+), GLD (2004+).
Each month-end: signal = mean return of the SAME calendar month over all prior years (min 5 years history).
Long top 3 (and top 5), equal weight, vs equal-weight all available. Cost 0.05%/side on turnover.
Also long-short top5-bottom5 (gross, info only). Pass = Sharpe >= 0.8 and excess t >= 2 in both halves."""
import numpy as np, pandas as pd, yfinance as yf
U = ['EWA','EWC','EWG','EWH','EWI','EWJ','EWK','EWL','EWM','EWN','EWO','EWP','EWQ','EWS','EWD','EWU','EWW','EWZ',
     'XLB','XLE','XLF','XLI','XLK','XLP','XLU','XLV','XLY','TLT','IEF','GLD']
px = yf.download(U, start='1996-01-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
m = px.resample('ME').last(); R = m.pct_change(fill_method=None)
COST = 0.0005
sig = pd.DataFrame(np.nan, index=R.index, columns=U)
for i, d in enumerate(R.index):
    nxt = (d + pd.offsets.MonthEnd(1)).month
    hist = R.loc[:d]; same = hist[hist.index.month == nxt]
    cnt = same.notna().sum(); s = same.mean(); s[cnt < 5] = np.nan
    sig.loc[d] = s
def run(k, ls=False):
    W = pd.DataFrame(0.0, index=R.index, columns=U)
    for d in R.index:
        s = sig.loc[d].dropna(); s = s[R.shift(-1).loc[d, s.index].notna()] if d != R.index[-1] else s
        if len(s) < 2 * k: continue
        o = s.sort_values(); W.loc[d, o.index[-k:]] = 1 / k
        if ls: W.loc[d, o.index[:k]] = -1 / k
    Wn = W.shift(1).fillna(0)
    gross = (Wn * R.fillna(0)).sum(axis=1)
    return gross - Wn.diff().abs().sum(axis=1).fillna(0) * COST, Wn
avail = sig.shift(1).notna() & R.notna()
ew = R.where(avail).mean(axis=1)
def st(x):
    x = x.dropna(); return dict(n=len(x), ret_yr=round(x.mean()*1200, 1), sharpe=round(x.mean()/x.std()*np.sqrt(12), 2), t=round(x.mean()/x.std()*np.sqrt(len(x)), 2))
rows = []
for nm, (x, _) in [('top3', run(3)), ('top5', run(5)), ('LS 5-5 (info)', run(5, True))]:
    for per, a, b in [('2002-13', '2002', '2013'), ('2014-26', '2014', '2026')]:
        ex = (x - (0 if 'LS' in nm else ew)).loc[a:b]
        s = st(x.loc[a:b]); e = st(ex)
        rows.append(dict(rule=nm, period=per, **s, excess_yr=e['ret_yr'], excess_t=e['t']))
for per, a, b in [('2002-13', '2002', '2013'), ('2014-26', '2014', '2026')]:
    rows.append(dict(rule='EW all', period=per, **st(ew.loc[a:b])))
out = pd.DataFrame(rows).to_markdown(index=False)
print(out)
open('m3_seasonality.md', 'w').write('# Same-calendar-month seasonality across 30 ETFs (13 Dec 2026)\n\n' + __doc__ + '\n\n' + out + '\n')
