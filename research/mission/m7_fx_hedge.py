"""L2: for a EUR investor in Nasdaq (option D's XNAS leg is UNhedged): unhedged vs always-hedged vs FX-momentum hedge.
Monthly, EUR returns. Hedged = QQQ USD return + (EUR 3m - USD 3m)/12 carry (forward hedge). Momentum hedge: hedge when
USD fell vs EUR over the last 3/6/12 months (EURUSD up). Hedged share class TER ~+0.2%/yr extra, switch cost 0.14%/order*2."""
import yfinance as yf, pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
q = yf.download('QQQ', start='1999-01-01', progress=False, auto_adjust=True, threads=False)['Close'].squeeze().resample('ME').last()
fx = pd.read_csv('research/mission/fred_DEXUSEU.csv', index_col=0, parse_dates=True).iloc[:, 0]
fx = pd.to_numeric(fx, errors='coerce').dropna().resample('ME').last()            # USD per EUR
us = pd.to_numeric(pd.read_csv('research/mission/fred_DTB3.csv', index_col=0, parse_dates=True).iloc[:, 0], errors='coerce').resample('ME').last()
eu = pd.read_csv('research/mission/fred_IR3TIB01EZM156N.csv', index_col=0, parse_dates=True).iloc[:, 0]
eu.index = eu.index + pd.offsets.MonthEnd(0)
d = pd.DataFrame({'q': q, 'fx': fx, 'us': us, 'eu': eu}).ffill().dropna()
rq = d.q.pct_change(); rfx = d.fx.pct_change()
unh = (1 + rq) / (1 + rfx) - 1                                       # EUR return, unhedged
hed = rq + (d.eu.shift(1) - d.us.shift(1)) / 1200 - 0.002 / 12      # hedged in EUR
cash = d.eu.shift(1) / 1200
def st(r):
    r = r.dropna(); x = r - cash.reindex(r.index)
    return f"CAGR {((1+r).prod()**(12/len(r))-1)*100:5.1f}%  Sharpe {x.mean()/x.std()*np.sqrt(12):4.2f}  vol {r.std()*np.sqrt(12)*100:4.1f}%"
out = ['# L2 EUR investor in Nasdaq: FX hedge choices (monthly, EUR)', '']
rules = {'unhedged': unh, 'always hedged': hed}
for lb in (3, 6, 12):
    h = (d.fx / d.fx.shift(lb) - 1).shift(1) > 0                    # EUR rising -> hedge USD
    sw = h.astype(int).diff().abs().fillna(0)
    rules[f'mom {lb}m hedge'] = np.where(h, hed, unh) - sw * 0.0028
for a, b in [('2000', '2012'), ('2013', '2026')]:
    out.append(f'## {a}-{b}')
    for k, r in rules.items():
        r = pd.Series(r, index=d.index)
        out.append(f"{k:15s} {st(r[a:b])}")
    for lb in (3, 6, 12):
        dd = (pd.Series(rules[f'mom {lb}m hedge'], index=d.index) - unh)[a:b].dropna()
        out.append(f"  mom {lb}m - unhedged {dd.mean()*1200:5.2f}%/yr t {dd.mean()/dd.std()*np.sqrt(len(dd)):5.2f}")
    out.append('')
print('\n'.join(out)); open('research/mission/m7_fx_hedge.md', 'w').write('\n'.join(out) + '\n')
