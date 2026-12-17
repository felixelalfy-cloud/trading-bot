"""Option D + jobless-claims rule (17 Dec 2026, run I): Nasdaq part x0.5 / x0 when initial claims 4w avg (7-day lag) > 1.15 x its 52w low
(m3_macro_timing.md rule C: halves S&P drawdown in both 1972-99 and 2000-26, Sharpe ~same). Option D is already vol-managed; does
claims add anything? 1,000 EUR, 1.40 EUR/ticket. Periods 2006-15 / 2016-26. Pass = Sharpe up >= 0.05 in both, DD not worse."""
import sys, os, numpy as np, pandas as pd, yfinance as yf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
import optd_shadow as od
HERE = os.path.dirname(os.path.abspath(__file__))
d = pd.read_csv(os.path.join(HERE, 'fred_ICSA.csv')); d.columns = ['date', 'v']; d['date'] = pd.to_datetime(d['date'])
c = d.set_index('date')['v'].astype(float); c4 = c.rolling(4).mean(); ratio = c4 / c4.rolling(52).min()
ratio.index = ratio.index + pd.Timedelta(days=7)
px = yf.download(["QQQ", "TLT", "GLD", "SHY"], start="2005-01-01", auto_adjust=True, progress=False)["Close"].dropna()
rat = ratio.reindex(ratio.index.union(px.index)).ffill().reindex(px.index)
orig = od.weights
def mk(mult):
    def weights(p):
        W = orig(p).copy()
        for dd in W.index:
            if rat.get(dd, 0) > 1.15:
                q = W.at[dd, 'QQQ']; W.at[dd, 'QQQ'] = q * mult; W.at[dd, 'SHY'] += q * (1 - mult)
        return W
    return weights
def st(r):
    eq = (1 + r).cumprod(); return r.mean() / r.std() * np.sqrt(252), eq.iloc[-1] ** (252 / len(r)) - 1, (eq / eq.cummax() - 1).min()
out = ['# Option D + jobless-claims rule (17 Dec 2026, run I)\n', __doc__, '\nSharpe / CAGR / maxDD, 1,000 EUR account.\n', '| variant | 2006-15 | 2016-26 |', '|---|---|---|']
for name, mult in [('live option D', 1.0), ('Nasdaq x0.5 when claims up 15%', 0.5), ('Nasdaq x0 when claims up 15%', 0.0)]:
    od.weights = mk(mult); r, W, q = od.run(px, start='2006-01-03'); od.weights = orig
    cc = ['{:.2f} / {:.1f}% / {:.0f}%'.format(a, b * 100, e * 100) for a, b, e in [st(r.loc['2006':'2015']), st(r.loc['2016':'2026'])]]
    out.append(f'| {name} | {cc[0]} | {cc[1]} |')
open(os.path.join(HERE, 'm7_optd_claims.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
