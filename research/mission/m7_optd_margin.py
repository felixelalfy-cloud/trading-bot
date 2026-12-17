"""Option D + margin-debt trend (17 Dec 2026, run H): Nasdaq part x0.5 (or 0) when FINRA margin debt (1-month lag) is below its
12-month average. Option D is already vol-managed; does the debt trend add anything? 1,000 EUR, 1.40 EUR/ticket.
Periods 2006-15 / 2016-26. Pass = Sharpe up >= 0.05 in both, DD not worse."""
import sys, os, numpy as np, pandas as pd, yfinance as yf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
import optd_shadow as od
HERE = os.path.dirname(os.path.abspath(__file__))
m = pd.read_excel(os.path.join(HERE, 'finra_margin.xlsx'))
m.index = pd.PeriodIndex(m['Year-Month'].astype(str), freq='M'); debt = m.iloc[:, 1].astype(float).sort_index()
lag = debt.shift(1); out_sig = (lag < lag.rolling(12).mean())     # True = debt below its 12m average (known at month end)
px = yf.download(["QQQ", "TLT", "GLD", "SHY"], start="2005-01-01", auto_adjust=True, progress=False)["Close"].dropna()
orig = od.weights
def mk(mult):
    def weights(p):
        W = orig(p).copy()
        for d in W.index:
            o = out_sig.get(pd.Period(d, 'M'), False)
            if o:
                q = W.at[d, 'QQQ']; W.at[d, 'QQQ'] = q * mult; W.at[d, 'SHY'] += q * (1 - mult)
        return W
    return weights
def st(r):
    eq = (1 + r).cumprod(); return r.mean() / r.std() * np.sqrt(252), eq.iloc[-1] ** (252 / len(r)) - 1, (eq / eq.cummax() - 1).min()
out = ['# Option D + margin-debt trend (17 Dec 2026, run H)\n', 'Sharpe / CAGR / maxDD, 1,000 EUR account.\n', '| variant | 2006-15 | 2016-26 |', '|---|---|---|']
for name, mult in [('live option D', 1.0), ('Nasdaq x0.5 when debt < 12m avg', 0.5), ('Nasdaq x0 when debt < 12m avg', 0.0)]:
    od.weights = mk(mult); r, W, q = od.run(px, start='2006-01-03'); od.weights = orig
    c = ['{:.2f} / {:.1f}% / {:.0f}%'.format(a, b * 100, d * 100) for a, b, d in [st(r.loc['2006':'2015']), st(r.loc['2016':'2026'])]]
    out.append(f'| {name} | {c[0]} | {c[1]} |')
open(os.path.join(HERE, 'm7_optd_margin.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
