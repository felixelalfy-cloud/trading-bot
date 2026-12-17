"""17 Dec 2026 (run J): option D sensitivity to the Nasdaq vol target (frozen rule uses 15%) and Nasdaq share (50%).
Not to re-pick the rule on the same data, but to show Felix the risk/return menu (all after 1.40 EUR tickets + spread).
Periods 2005-15 / 2016-26. Also 100% QQQ, 50/50 QQQ/SHY static."""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import optd_shadow as o
px = o.download(["QQQ", "TLT", "GLD", "SHY"], start="2004-06-01").dropna()
orig = o.weights
def mk(target, share):
    def w(px):
        T = orig(px); vol = pd.Series(px["QQQ"].pct_change().rolling(21).std().mul(np.sqrt(252)).loc[list(T.index)].values, index=T.index)
        q = np.minimum(1.0, target / vol).fillna(0); rot_cash = T["SHY"] - 0.5 * (1 - np.minimum(1.0, 0.15 / vol).fillna(0))
        T2 = T.copy(); T2["QQQ"] = share * q; T2["TLT"] *= (1 - share) / 0.5; T2["GLD"] *= (1 - share) / 0.5
        T2["SHY"] = share * (1 - q) + rot_cash * (1 - share) / 0.5; return T2
    return w
def stats(r):
    eq = (1 + r).cumprod(); y = len(r) / 252
    return f"{(eq.iloc[-1] ** (1 / y) - 1) * 100:.1f}% / {r.mean() / r.std() * np.sqrt(252):.2f} / {((eq / eq.cummax()) - 1).min() * 100:.0f}%"
out = ["# Option D: vol target / Nasdaq share menu (17 Dec 2026, run J)", "", "CAGR / Sharpe / max DD, USD proxies, after costs.", "",
       "| variant | 2005-15 | 2016-26 |", "|---|---|---|"]
for tgt, sh in ((0.10, 0.5), (0.15, 0.5), (0.20, 0.5), (0.25, 0.5), (0.15, 0.7), (0.20, 0.7), (0.25, 0.7)):
    o.weights = mk(tgt, sh); r, W, q = o.run(px, start="2005-01-01"); o.weights = orig
    out.append(f"| target {tgt:.0%}, Nasdaq share {sh:.0%}{' (LIVE RULE)' if (tgt, sh) == (0.15, 0.5) else ''} | {stats(r.loc[:'2015'])} | {stats(r.loc['2016':])} |")
R = px.pct_change().fillna(0)
out.append(f"| QQQ buy & hold | {stats(R.QQQ.loc['2005':'2015'])} | {stats(R.QQQ.loc['2016':])} |")
mix = 0.5 * R.QQQ + 0.5 * R.SHY
out.append(f"| 50% QQQ / 50% cash static | {stats(mix.loc['2005':'2015'])} | {stats(mix.loc['2016':])} |")
open(__file__.replace(".py", ".md"), "w").write("\n".join(out) + "\n"); print("\n".join(out))
