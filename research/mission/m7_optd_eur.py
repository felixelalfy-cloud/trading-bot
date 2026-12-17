"""Option D for a EUR investor (17 Dec 2026, run I). Felix's account is in EUR and the UCITS legs (XNAS, IS04, 4GLD) are unhedged, so
his returns = USD asset returns x EUR/USD, and his cash leg is a EUR money-market fund (XEON), not SHY.
Variants (all measured in EUR, 1,000 EUR, 1.40 EUR/ticket):
  live   = signals from USD prices (as optd_ticket does with US proxies), returns in EUR
  eurSig = signals (vol, 126d momentum) from EUR-converted prices
Cash leg in EUR = XEON.DE (from 2007; before that 0). Periods 2008-15 / 2016-26. Also the plain USD view for reference.
Question: does the frozen USD rule still hold for a EUR investor, and should signals use EUR prices? Pass for a change = +0.05 Sharpe both."""
import sys, os, numpy as np, pandas as pd, yfinance as yf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
import optd_shadow as od
H = os.path.dirname(os.path.abspath(__file__))
raw = yf.download(["QQQ", "TLT", "GLD", "SHY", "EURUSD=X", "XEON.DE"], start="2006-06-01", end="2026-12-17", auto_adjust=True, progress=False)["Close"]
fx = raw["EURUSD=X"].ffill()   # USD per EUR
usd = raw[["QQQ", "TLT", "GLD", "SHY"]].dropna()
fx = fx.reindex(usd.index).ffill()
eur = usd[["QQQ", "TLT", "GLD"]].div(fx, axis=0)
xeon = raw["XEON.DE"].reindex(usd.index).ffill()
eur["SHY"] = xeon.fillna(xeon.dropna().iloc[0])      # flat before XEON data
eur = eur.dropna()
orig = od.weights
def st(r):
    eq = (1 + r).cumprod(); return r.mean() / r.std() * np.sqrt(252), eq.iloc[-1] ** (252 / len(r)) - 1, (eq / eq.cummax() - 1).min()
res = {}
W_usd = orig(usd)
od.weights = lambda p: W_usd          # signals fixed from USD prices
res['live: USD signals, EUR returns'] = od.run(eur, start='2008-01-02')[0]
od.weights = orig
res['EUR signals, EUR returns'] = od.run(eur, start='2008-01-02')[0]
res['reference: USD investor (SHY cash)'] = od.run(usd, start='2008-01-02')[0]
qe = eur["QQQ"].pct_change().loc['2008':]
res['buy & hold Nasdaq in EUR'] = qe
out = ['# Option D for a EUR investor (17 Dec 2026, run I)\n', __doc__, '\nSharpe / CAGR / maxDD\n', '| variant | 2008-15 | 2016-26 |', '|---|---|---|']
for k, r in res.items():
    c = ['{:.2f} / {:.1f}% / {:.0f}%'.format(a, b * 100, d * 100) for a, b, d in [st(r.loc['2008':'2015'].dropna()), st(r.loc['2016':'2026'].dropna())]]
    out.append(f'| {k} | {c[0]} | {c[1]} |')
print('\n'.join(out[-6:]))
open(os.path.join(H, 'm7_optd_eur.md'), 'w').write('\n'.join(out) + '\n')
