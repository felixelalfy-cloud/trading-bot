"""Flight-to-quality reversal (12 Dec 2026, worker): after a big equity down day, do Treasuries (TLT/IEF) or gold (GLD) give back
their safe-haven gain over the next 1-3 days, and does SPY/QQQ bounce more than MRD already captures?
Rule fixed in advance: trigger = SPY close-to-close <= -2% (also <= -1.5%); forward returns days +1..+1 and +1..+3 from the
trigger close. 2003-14 / 2015-26. Pass = same sign, |t| >= 2 in both, > 6 bp after costs."""
import numpy as np, pandas as pd, yfinance as yf
px = yf.download(['SPY', 'QQQ', 'TLT', 'IEF', 'GLD'], start='2002-08-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
r = px.pct_change(); rows = []
for thr in (-0.02, -0.015):
    trig = r['SPY'] <= thr
    for s in ['TLT', 'IEF', 'GLD', 'QQQ']:
        for h in (1, 3):
            f = px[s].shift(-h) / px[s] - 1; base = f.copy()
            for per, a, b in [('2003-14', '2003', '2014'), ('2015-26', '2015', '2026')]:
                x = f.loc[a:b].dropna(); m = trig.reindex(x.index).fillna(False).astype(bool)
                i, o = x[m], x[~m]; se = np.sqrt(i.var() / len(i) + o.var() / len(o))
                rows.append(dict(trigger=f'SPY <= {thr*100:.1f}%', sym=s, h=h, per=per, n=len(i), after_bp=round(i.mean() * 1e4, 1), other_bp=round(o.mean() * 1e4, 1), diff_t=round((i.mean() - o.mean()) / se, 2)))
t = pd.DataFrame(rows); print(t.to_markdown(index=False))
w = t.pivot_table(index=['trigger', 'sym', 'h'], columns='per', values='diff_t')
print('\nsame sign |t|>=2 both:', int((((w['2003-14'] >= 2) & (w['2015-26'] >= 2)) | ((w['2003-14'] <= -2) & (w['2015-26'] <= -2))).sum()))
