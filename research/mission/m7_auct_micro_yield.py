"""12 Dec 2026 (worker, M7): could the pre-auction effect run with real money on a small account via CME Micro 30-Year Yield
futures (30Y; 10 USD per basis point, tick 0.1 bp = 1 USD)? Long the YIELD future = bet on rising yields = short bonds.
Data: FRED DGS30 (constant-maturity 30y yield, daily). Window as the paper sleeve: yield change from the close of day -5 to the
close of the auction day. Cost per round trip: IBKR ~0.85 USD x2 commission + ~0.5 USD x2 exchange/reg + 1 tick slippage = ~3.7 USD.
Per window and per year, 1 contract. 2006 (30y reintroduced) - 2026."""
import pandas as pd, numpy as np
Y = pd.read_csv('fred_DGS30.csv', index_col=0, parse_dates=True).iloc[:, 0].apply(pd.to_numeric, errors='coerce').dropna()
A = pd.to_datetime(pd.read_csv('auction_dates_30y.csv').date)
idx = Y.index; rows = []
for a in A[A >= '2006-02-01']:
    i = idx.searchsorted(a)
    if i >= len(idx) or idx[i] != a or i < 5: continue
    rows.append(dict(auction=a, dy_bp=(Y.iloc[i] - Y.iloc[i - 5]) * 100))
W = pd.DataFrame(rows).set_index('auction'); W['pnl'] = W.dy_bp * 10 - 3.7
COST = 3.7
out = []
for per, a, b in [('2006-12', '2006', '2012'), ('2013-19', '2013', '2019'), ('2020-26', '2020', '2026'), ('all', '2006', '2026')]:
    x = W.loc[a:b]
    yrs = x.groupby(x.index.year).pnl.sum()
    out.append(dict(period=per, windows=len(x), mean_dy_bp=round(x.dy_bp.mean(), 2), t=round(x.dy_bp.mean() / x.dy_bp.std() * np.sqrt(len(x)), 2),
                    pnl_per_window_usd=round(x.pnl.mean(), 1), sd_window_usd=round(x.pnl.std()), worst_window_usd=round(x.pnl.min()),
                    pnl_per_year_usd=round(yrs.mean()), worst_year_usd=round(yrs.min()), years_up=f"{(yrs > 0).sum()}/{len(yrs)}",
                    sharpe_yr=round(yrs.mean() / yrs.std(), 2)))
D = pd.DataFrame(out); print(D.to_string())
yr = W.groupby(W.index.year).pnl.sum().round(0)
md = ("# M7: pre-auction short via Micro 30-Year Yield futures, 1 contract (12 Dec 2026)\n\n" + D.to_markdown(index=False) +
      "\n\n## Per year (USD, 1 contract)\n\n" + yr.to_frame().T.to_markdown() +
      "\n\nNotes: DGS30 is a constant-maturity yield, the future tracks the on-the-run 30y yield (close enough for a sign/size check). "
      "Margin per contract is roughly a few hundred USD (check IBKR). 1 contract on ~1,000 EUR = very high risk per window.\n")
open('m7_auct_micro_yield.md', 'w').write(md); print(yr.to_string())
