"""12 Dec 2026 pm (worker, M7): a ~5-10k USD IBKR account: 50% option D (tools/optd_shadow rules, fees scaled to the account)
+ 50% basket MRD (point-in-time top-4, 0.05%/side, the basket gets 50% of the account -> ~0.07%/side at 5k). vs option D alone
and QQQ. Correlation option D vs basket."""
import sys, os, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, "../../tools"))
import optd_shadow as od
from lib import stats
ns = {}; exec(open(os.path.join(here, "m7_mrd_basket_pit.py")).read().split("rows = []")[0], ns)
pos, trn, br = ns["pos"], ns["trn"], ns["br"]
px = yf.download(["QQQ", "TLT", "GLD", "SHY"], start="2004-01-01", end="2026-12-12", auto_adjust=True, progress=False)["Close"].dropna()
rows = []
for acct, bcost in [(5000 / 1.17 * 1.0, 0.0007), (10000 / 1.17, 0.0005)]:
    d, _, q = od.run(px, start="2005-01-01", acct=acct)
    b = (pos * br - trn * bcost).reindex(d.index).fillna(0)
    mix = 0.5 * d + 0.5 * b
    for per, a, e in [("2005-15", "2005", "2015"), ("2016-26", "2016", "2026")]:
        for nm, r in [("option D", d), ("basket MRD", b), ("50/50 mix", mix), ("QQQ", q)]:
            s = stats(r.loc[a:e]); rows.append(dict(account_eur=round(acct * 1.17 / 1.0), what=nm, period=per, **s))
        rows.append(dict(account_eur=round(acct * 1.17), what="corr D vs basket", period=per, cagr=round(d.loc[a:e].corr(b.loc[a:e]), 2)))
D = pd.DataFrame(rows); md = ["# IBKR ~5-10k: option D + basket MRD (12 Dec 2026 pm, worker)", "", D.to_markdown(index=False)]
open(os.path.join(here, "m7_optd_basket.md"), "w").write("\n".join(md)); print("\n".join(md))
