"""Month-end window (last 3 trading days) in equity 'bond proxies' (12 Dec 2026, worker). If month-end index extension lifts
Treasuries, rate-sensitive equities (utilities XLU, REITs VNQ/IYR, staples XLP, preferreds PFF) may follow. Same rule as tme:
hold the last 3 trading days (return days -2..0 from the close of day -3). 2005-15 / 2016-26. Pass = t >= 2 both, then
a +0.05 Sharpe add-on test next to the live core is needed (not done unless it passes)."""
import numpy as np, pandas as pd, yfinance as yf
S = ['XLU', 'VNQ', 'IYR', 'XLP', 'PFF', 'TLT']
px = yf.download(S, start='2004-12-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
idx = px.index; ym = idx.to_period('M')
rank = pd.Series(1, index=idx).groupby(ym).cumsum(); cnt = pd.Series(1, index=idx).groupby(ym).transform('sum')
win = (cnt - rank) < 3
rows = []
for s in S:
    r = px[s].pct_change()
    for per, a, b in [('2005-15', '2005', '2015'), ('2016-26', '2016', '2026-11')]:
        x = r.loc[a:b].dropna(); m = win.reindex(x.index).astype(bool); i, o = x[m], x[~m]
        se = np.sqrt(i.var() / len(i) + o.var() / len(o))
        yrs = i.groupby(i.index.year).sum()
        rows.append(dict(sym=s, per=per, win_bp=round(i.mean() * 1e4, 1), other_bp=round(o.mean() * 1e4, 1), diff_t=round((i.mean() - o.mean()) / se, 2), years_pos=f"{(yrs > 0).sum()}/{len(yrs)}"))
print(pd.DataFrame(rows).to_markdown(index=False))
# overlap with tme: correlation of window returns with TLT window returns
wr = px.pct_change()[win.values].groupby(ym[win.values]).sum()
print('\nCorrelation of monthly window returns with TLT window:', wr.corr()['TLT'].round(2).to_dict())
# basket VNQ+PFF (pre-specified after seeing single-name t: treat as a weaker, post-hoc check)
r = px[['VNQ', 'PFF']].pct_change().mean(axis=1)
print('\nVNQ+PFF basket:')
for per, a, b in [('2008-15', '2008', '2015'), ('2016-26', '2016', '2026-11')]:
    x = r.loc[a:b].dropna(); m = win.reindex(x.index).astype(bool); i, o = x[m], x[~m]
    se = np.sqrt(i.var() / len(i) + o.var() / len(o)); sl = x * m - m.astype(float).diff().abs().fillna(0) * 0.0003
    print(per, f"window {i.mean()*1e4:.1f} bp vs {o.mean()*1e4:.1f}, t {(i.mean()-o.mean())/se:.2f}, sleeve (100% in window) Sharpe {sl.mean()/sl.std()*np.sqrt(252):.2f}, %/yr {sl.mean()*252*100:.2f}")
