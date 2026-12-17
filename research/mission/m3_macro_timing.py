"""Macro in/out timing for a low-turnover real-money account (17 Dec 2026, run I). NEW data (FRED): NFCI (Chicago Fed financial
conditions, weekly 1971+), ICSA (initial jobless claims, weekly 1967+), T10Y3M (yield curve, daily 1982+), DTB3 for cash.
Pre-registered rules, checked at each month-end with a 7-day publication lag, hold S&P 500 (^GSPC + 2%/yr dividend proxy before 1993,
SPY adj after) or 3m T-bills for the next month; cost 0.14%/switch (IBKR small account):
  A NFCI: out if NFCI > 0 (tighter than average)    B NFCI trend: out if NFCI 4w avg rose over 13 weeks
  C claims: out if ICSA 4w avg > 1.15 x its 52w low   D curve: out if T10Y3M < 0
Periods 1972-1999 / 2000-2026 (curve from 1983). Pass = Sharpe > buy & hold in BOTH periods and drawdown smaller.
Also QQQ 2000-26 as the asset (option D's core)."""
import os, io, subprocess, numpy as np, pandas as pd, yfinance as yf
H = os.path.dirname(os.path.abspath(__file__))
def fred(i):
    p = os.path.join(H, f'fred_{i}.csv')
    if not os.path.exists(p):
        t = subprocess.run(['curl', '-sL', f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={i}'], capture_output=True, text=True).stdout
        open(p, 'w').write(t)
    d = pd.read_csv(p); d.columns = ['date', 'v']; d['date'] = pd.to_datetime(d['date'])
    return pd.to_numeric(d.set_index('date')['v'], errors='coerce').dropna()
nfci, icsa, curve, tb = fred('NFCI'), fred('ICSA'), fred('T10Y3M'), fred('DTB3')
px = yf.download(['^GSPC', 'SPY', 'QQQ'], start='1960-01-01', end='2026-12-17', auto_adjust=True, progress=False)['Close']
me = px['^GSPC'].resample('ME').last().index
g = px['^GSPC'].resample('ME').last().pct_change() + 0.02 / 12
spy = px['SPY'].resample('ME').last().pct_change(); g.loc[spy.dropna().index] = spy.dropna()
qqq = px['QQQ'].resample('ME').last().pct_change()
cash = (tb.resample('ME').last() / 100 / 12).reindex(me).ffill().shift(1)  # this month's bill return known at start
def asof(s, lag=7):
    s2 = s.copy(); s2.index = s2.index + pd.Timedelta(days=lag)
    return s2.reindex(s2.index.union(me)).ffill().reindex(me)
sig = pd.DataFrame(index=me)
def flag(x, cond):  # 1 = in, 0 = out, NaN where the data does not exist yet
    return pd.Series(np.where(x.isna(), np.nan, cond(x).astype(float)), index=x.index)
sig['A'] = flag(asof(nfci), lambda x: x <= 0)
n4 = nfci.rolling(4).mean(); sig['B'] = flag(asof(n4 - n4.shift(13)), lambda x: x <= 0)
c4 = icsa.rolling(4).mean(); sig['C'] = flag(asof(c4 / c4.rolling(52).min()), lambda x: x <= 1.15)
sig['D'] = flag(asof(curve, 1), lambda x: x >= 0)
def run(asset, s):
    pos = s.shift(1)  # decided at month-end t-1, held during month t
    ok = pos.notna() & asset.notna() & cash.notna()
    p = pos[ok].astype(float); r = p * asset[ok] + (1 - p) * cash[ok] - p.diff().abs().fillna(0) * 0.0014
    return r
def st(r, c):
    ex = r - c.reindex(r.index); eq = (1 + r).cumprod()
    return dict(n=len(r), cagr=round((eq.iloc[-1] ** (12 / len(r)) - 1) * 100, 1), sharpe=round(ex.mean() / ex.std() * 12 ** .5, 2),
                maxdd=round((eq / eq.cummax() - 1).min() * 100, 1))
rows = []
for name, asset, pers in [('S&P', g, [('1972-99', '1972', '1999'), ('2000-26', '2000', '2026')]), ('QQQ', qqq, [('2000-12', '2000', '2012'), ('2013-26', '2013', '2026')])]:
    for per, a, b in pers:
        bh = asset.loc[a:b].dropna(); bh = bh[cash.reindex(bh.index).notna()]
        rows.append(dict(asset=name, period=per, rule='buy&hold', time_in=100, switches_yr=0, **st(bh, cash)))
        for k in 'ABCD':
            s = sig[k].loc[a:b]
            if s.notna().sum() < 100: continue
            r = run(asset, sig[k]).loc[a:b]
            pp = sig[k].shift(1).loc[r.index].astype(float)
            rows.append(dict(asset=name, period=per, rule=k, time_in=round(pp.mean() * 100), switches_yr=round(pp.diff().abs().sum() / len(pp) * 12, 1), **st(r, cash)))
T = pd.DataFrame(rows); o = T.to_markdown(index=False); print(o)
now = {k: bool(sig[k].dropna().iloc[-1]) for k in 'ABCD'}; print('now IN?', now, 'NFCI', nfci.iloc[-1], nfci.index[-1].date(), 'ICSA ratio', round((c4 / c4.rolling(52).min()).iloc[-1], 3), 'curve', curve.iloc[-1])
open(os.path.join(H, 'm3_macro_timing.md'), 'w').write('# Macro in/out timing: NFCI, jobless claims, yield curve (17 Dec 2026, run I)\n\n' + __doc__ + '\n\n' + o + f'\n\nSignals now (IN = hold stocks): {now}\n')
