"""'Net liquidity' = Fed balance sheet (WALCL) - Treasury General Account (WTREGEN) - reverse repo (RRPONTSYD) (17 Dec 2026, run I).
Popular claim (2021-23): stocks follow net liquidity. NEW data (FRED, weekly Wednesday levels, published Thursday 16:30 ET -> use from
Friday). Tests: (1) 4-week change of net liquidity (z vs 52w) -> next 4-week QQQ/SPY return, regression t; (2) in/out: hold QQQ when the
4w change > 0, else T-bills, weekly, 0.03%/side (Alpaca ETF). Periods 2003-14 / 2015-26. Pass = t >= 2 same sign both periods and
in/out Sharpe > buy & hold in both."""
import os, subprocess, numpy as np, pandas as pd, yfinance as yf
H = os.path.dirname(os.path.abspath(__file__))
def fred(i):
    p = os.path.join(H, f'fred_{i}.csv')
    if not os.path.exists(p):
        open(p, 'w').write(subprocess.run(['curl', '-sL', f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={i}'], capture_output=True, text=True).stdout)
    d = pd.read_csv(p); d.columns = ['date', 'v']; d['date'] = pd.to_datetime(d['date'])
    return pd.to_numeric(d.set_index('date')['v'], errors='coerce').dropna()
walcl, tga, rrp, tb = fred('WALCL'), fred('WTREGEN'), fred('RRPONTSYD'), fred('DTB3')
wk = walcl.index  # Wednesdays
rr = rrp.reindex(rrp.index.union(wk)).ffill().reindex(wk).fillna(0)
nl = (walcl - tga.reindex(wk).ffill() - rr * 1000).dropna()  # WALCL/WTREGEN in USD mn, RRP in USD bn
nl.index = nl.index + pd.Timedelta(days=2)  # usable from Friday close
px = yf.download(['QQQ', 'SPY'], start='2002-06-01', end='2026-12-17', auto_adjust=True, progress=False)['Close']
fri = px.resample('W-FRI').last().dropna()
sig = nl.reindex(nl.index.union(fri.index)).ffill().reindex(fri.index)
d4 = sig.pct_change(4)
z = (d4 - d4.rolling(52).mean()) / d4.rolling(52).std()
cash = (tb.reindex(tb.index.union(fri.index)).ffill().reindex(fri.index) / 100 / 52)
rows = []
for s in ['QQQ', 'SPY']:
    r = fri[s].pct_change(); f4 = fri[s].shift(-4) / fri[s] - 1
    for per, a, b in [('2003-14', '2003', '2014'), ('2015-26', '2015', '2026')]:
        x = pd.DataFrame({'z': z, 'f': f4}).loc[a:b].dropna()
        beta = np.polyfit(x.z, x.f, 1)[0]; res = x.f - np.polyval(np.polyfit(x.z, x.f, 1), x.z)
        se = res.std() / (x.z.std() * np.sqrt(len(x) / 4))  # overlap-adjusted (n/4 independent obs)
        pos = (d4.shift(1) > 0).astype(float).loc[a:b]; rt = r.loc[a:b]; c = cash.loc[a:b]
        strat = pos * rt + (1 - pos) * c - pos.diff().abs().fillna(0) * 0.0006
        sh = lambda q: (q - c).mean() / (q - c).std() * np.sqrt(52)
        eqs = (1 + strat).cumprod(); eqb = (1 + rt.fillna(0)).cumprod()
        rows.append(dict(sym=s, period=per, beta_per_z_pct=round(beta * 100, 2), t=round(beta / se, 2), time_in=round(pos.mean() * 100),
                         sharpe_inout=round(sh(strat), 2), sharpe_bh=round(sh(rt.fillna(0)), 2), dd_inout=round((eqs / eqs.cummax() - 1).min() * 100, 1),
                         dd_bh=round((eqb / eqb.cummax() - 1).min() * 100, 1)))
T = pd.DataFrame(rows); o = T.to_markdown(index=False); print(o)
print('now: net liq 4w change %.2f%%, z %.2f' % (d4.iloc[-1] * 100, z.iloc[-1]), fri.index[-1].date())
open(os.path.join(H, 'm3_net_liquidity.md'), 'w').write('# Net liquidity (Fed balance sheet - TGA - RRP) and stocks (17 Dec 2026, run I)\n\n' + __doc__ + '\n\n' + o +
     '\n\nnow: net liquidity 4w change %.2f%%, z %.2f\n' % (d4.iloc[-1] * 100, z.iloc[-1]))
