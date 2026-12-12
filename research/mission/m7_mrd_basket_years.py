"""12 Dec 2026 pm (worker, M7): per-year table of the point-in-time basket MRD at 0.05%/side vs QQQ buy & hold."""
import numpy as np, pandas as pd
ns = {}; exec(open("m7_mrd_basket_pit.py").read().split("rows = []")[0], ns)
pos, trn, br, R = ns["pos"], ns["trn"], ns["br"], ns["R"]
r = (pos * br - trn * 0.0005).loc["2005":]; q = R["QQQ"].loc["2005":]
Y = pd.DataFrame({"basket_mrd_pct": ((1 + r).groupby(r.index.year).prod() - 1) * 100, "qqq_pct": ((1 + q).groupby(q.index.year).prod() - 1) * 100,
                  "basket_maxdd_pct": r.groupby(r.index.year).apply(lambda x: (((1 + x).cumprod() / (1 + x).cumprod().cummax()) - 1).min() * 100),
                  "days_in_market_pct": pos.loc["2005":].groupby(pos.loc["2005":].index.year).mean() * 100}).round(1)
md = ["# Basket MRD per year (point-in-time top-4, 0.05%/side) (12 Dec 2026 pm, worker)", "", Y.to_markdown(), "",
      f"Losing years: {(Y.basket_mrd_pct < 0).sum()} of {len(Y)}; beat QQQ in {(Y.basket_mrd_pct > Y.qqq_pct).sum()} of {len(Y)} years."]
open("m7_mrd_basket_years.md", "w").write("\n".join(md)); print("\n".join(md))
