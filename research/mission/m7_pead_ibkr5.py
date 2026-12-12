"""12 Dec 2026 pm (worker, M7): follow-up to m7_pead_ibkr.md: 5 positions with fractional shares (~200 EUR each on ~1,000 EUR)
at IBKR's USD 1 minimum -> ~0.5%/side. Strong events only, both universes, 40d, entry at the next open. Plus 0.25%/side
(an account of ~2,000 EUR) for reference."""
import numpy as np, pandas as pd
ns = {}; exec(open("m7_pead_ibkr.py").read().split("rows = []")[0], ns)
from lib import stats, alpha
R = ns["R"]; rows = []
for cost in (0.005, 0.0025):
    r = ns["sim"](5, "open", cost=cost)
    for per, a, b in [('2004-12', '2004', '2012'), ('2013-19', '2013', '2019'), ('2020-26', '2020', '2026'), ('all', '2004', '2026')]:
        x = r.loc[a:b]; rows.append(dict(cost_side=cost, period=per, **stats(x), **alpha(x, R['SPY'].loc[a:b])))
for per, a, b in [('2004-12', '2004', '2012'), ('2013-19', '2013', '2019'), ('2020-26', '2020', '2026'), ('all', '2004', '2026')]:
    rows.append(dict(cost_side='SPY hold', period=per, **stats(R['SPY'].loc[a:b])))
D = pd.DataFrame(rows); md = ["# PEAD 5 slots, fractional, IBKR costs (12 Dec 2026 pm, worker)", "", D.to_markdown(index=False)]
open("m7_pead_ibkr5.md", "w").write("\n".join(md)); print("\n".join(md))
