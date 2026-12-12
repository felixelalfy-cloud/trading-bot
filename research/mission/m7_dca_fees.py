"""M7 (12 Dec 2026, worker): fee math for Felix adding money to IBKR regularly (student budget).
IBKR Germany, Xetra ETF, fixed-ish: max(1.25 EUR, 0.05%) + ~0.15 EUR exchange/clearing ~= 1.40 EUR per order (as in m5).
Compare buying every month vs every 2 / 3 / 6 months with the same monthly saving. Cost of waiting = expected return lost on cash
while it waits (assume 8%/yr equity premium over 2% cash = 6%/yr -> 0.5%/month)."""
import pandas as pd
rows = []
for m in (25, 50, 100, 200, 500):
    for every in (1, 2, 3, 6):
        order = m * every; fee = max(1.25, 0.0005 * order) + 0.15
        fee_pct_yr = fee * (12 / every) / (m * 12) * 100                       # % of yearly saving
        wait = 0.5 * (every - 1) / 2                                           # avg months waiting x 0.5%/month, % of each saving
        rows.append(dict(monthly_eur=m, buy_every_months=every, order_eur=order, fee_eur=round(fee, 2),
                         fee_pct_of_saving=round(fee_pct_yr, 2), waiting_cost_pct=round(wait, 2), total_pct=round(fee_pct_yr + wait, 2)))
df = pd.DataFrame(rows); print(df.to_markdown(index=False))
best = df.loc[df.groupby('monthly_eur').total_pct.idxmin(), ['monthly_eur', 'buy_every_months', 'total_pct']]
print('\nbest frequency per monthly saving:'); print(best.to_markdown(index=False))
