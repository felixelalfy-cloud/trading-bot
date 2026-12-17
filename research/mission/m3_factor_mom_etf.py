"""L1b: implementable factor momentum with long-only factor ETFs (relative to SPY).
Monthly: hold equal weight the ETFs whose last-month return beat SPY (else SPY). Cost 0.03%/side on turnover.
Also French-data TSFM-EW 1m for 2010-2026 (recent decade check)."""
import yfinance as yf, pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
E = ['MTUM', 'VLUE', 'QUAL', 'USMV', 'IWM', 'SIZE']
px = yf.download(E + ['SPY'], start='2013-07-01', progress=False, auto_adjust=True, threads=False)['Close']
m = px.resample('ME').last().pct_change().dropna(how='all')
ex = m[E].sub(m['SPY'], axis=0)
sig = (ex.shift(1) > 0)
w = sig.div(sig.sum(1).replace(0, np.nan), axis=0)
w = w.where(m[E].notna(), 0)
spyw = 1 - w.sum(1)
r = (w * m[E].fillna(0)).sum(1) + spyw * m['SPY']
turn = w.diff().abs().sum(1) + spyw.diff().abs()
r = (r - turn * 0.0003).iloc[2:]
def st(x):
    x = x.dropna(); return f"CAGR {((1+x).prod()**(12/len(x))-1)*100:5.1f}%  Sharpe {x.mean()/x.std()*np.sqrt(12):4.2f}  n {len(x)}"
d = r - m['SPY'].reindex(r.index)
out = ['', '## ETF version (MTUM VLUE QUAL USMV IWM SIZE vs SPY, 1m relative momentum, 0.03%/side)',
       f"rule {st(r)}", f"SPY  {st(m['SPY'].reindex(r.index))}",
       f"rule-SPY mean {d.mean()*1200:.2f}%/yr t {d.mean()/d.std()*np.sqrt(len(d)):.2f}"]
for a, b in [('2014', '2019'), ('2020', '2026')]:
    dd = d[a:b]; out.append(f"  {a}-{b}: rule-SPY {dd.mean()*1200:5.2f}%/yr t {dd.mean()/dd.std()*np.sqrt(len(dd)):5.2f}")
print('\n'.join(out))
open('research/mission/m3_factor_mom.md', 'a').write('\n'.join(out) + '\n')
