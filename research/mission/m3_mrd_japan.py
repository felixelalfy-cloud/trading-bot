"""17 Dec 2026 (run M): follow-up of m1_rsi2_intl.md (Japan market mean-reverting since 2008, RSI dip t 4.0 on KF local-close data).
Tradable on Alpaca = EWJ (NY hours, asynchronous to Tokyo). Live MRD rule on EWJ: buy close if IBS < 0.3 OR (RSI2 < 20 AND close > SMA200),
hold while signal on (exit next close when signal off), 0.03%/side. Also SPY for comparison. Halves 2000-07 / 2008-26 (2008-26 is where
the KF data said 'works' -> only the 2000-07 half and EWJ's own NY-close behaviour are new). Pass = Sharpe >= 0.8 and t >= 2 in 2008-26,
and > 0 in 2000-07, and correlation to the live QQQ MRD < 0.5."""
import numpy as np, pandas as pd, yfinance as yf
d = yf.download(["EWJ", "SPY", "QQQ"], start="1999-01-01", auto_adjust=True, progress=False, threads=False)
def mrd(s):
    c, h, l = d["Close"][s], d["High"][s], d["Low"][s]
    ibs = (c - l) / (h - l); dl = c.diff(); up = dl.clip(lower=0).ewm(alpha=0.5).mean(); dn = (-dl.clip(upper=0)).ewm(alpha=0.5).mean()
    rsi = 100 - 100 / (1 + up / dn); sig = ((ibs < 0.3) | ((rsi < 20) & (c > c.rolling(200).mean()))).astype(float)
    pos = sig.shift(1).fillna(0); r = c.pct_change().fillna(0)
    return pos * r - pos.diff().abs().fillna(0) * 0.0003, pos
rows = []; R = {}
for s in ("EWJ", "SPY", "QQQ"):
    r, pos = mrd(s); R[s] = r
    for p, a, b in (("2000-07", "2000", "2007"), ("2008-26", "2008", "2026")):
        x = r[a:b]; eq = (1 + x).cumprod()
        rows.append(dict(sym=s, period=p, sharpe=round(x.mean() / x.std() * np.sqrt(252), 2), t=round(x.mean() / x.std() * np.sqrt(len(x)), 2),
                         cagr=round((eq.iloc[-1] ** (252 / len(x)) - 1) * 100, 1), dd=round((eq / eq.cummax() - 1).min() * 100, 1), expo=round(pos[a:b].mean(), 2)))
t = pd.DataFrame(rows)
cor = pd.DataFrame(R)["2008":].corr().round(2)
open(__file__.replace(".py", ".md"), "w").write("# MRD on EWJ (17 Dec 2026, run M)\n\n" + __doc__.split("\n", 1)[1] + "\n\n" + t.to_markdown(index=False) + "\n\nCorrelation 2008-26:\n\n" + cor.to_markdown() + "\n")
print(t.to_string()); print(cor)
