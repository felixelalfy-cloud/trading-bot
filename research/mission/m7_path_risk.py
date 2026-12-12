"""13 Dec 2026 (worker, M7): DAILY path risk of the yield-futures plan on a ~1,000 EUR (~1,150 USD) account.
Legs (as tools/yield_ticket.py): auct = long 1 Micro 30Y yield future from close of day -5 to the auction-day close (DGS30);
tme = short 1 Micro 5Y yield future (5YY) from close of the 4th-last trading day to the last trading day close (DGS5).
10 USD per bp, 3.7 USD cost per round trip (charged on entry day). Fixed 1 contract (no compounding).
Outputs: worst intra-trade loss (mark-to-market), max account drawdown, worst rolling 12 months, bootstrap odds of a
12-month loss > 25% / 50% of the account (window-level resampling), share of days with a position open."""
import pandas as pd, numpy as np
def fred(n):
    s = pd.read_csv(f'fred_{n}.csv', index_col=0, parse_dates=True).iloc[:, 0]
    return pd.to_numeric(s, errors='coerce').dropna()
Y30, Y5 = fred('DGS30'), fred('DGS5')
idx = Y30.index.intersection(Y5.index); idx = idx[idx >= '2006-01-01']
Y30, Y5 = Y30.reindex(idx), Y5.reindex(idx)
A = pd.to_datetime(pd.read_csv('auction_dates_30y.csv').date)
pos30 = pd.Series(0.0, idx); pos5 = pd.Series(0.0, idx); cost = pd.Series(0.0, idx); trades = []
for a in A[A >= '2006-02-01']:
    i = idx.searchsorted(a)
    if i >= len(idx) or idx[i] != a or i < 5: continue
    pos30.iloc[i - 4:i + 1] += 1; cost.iloc[i - 4] += 3.7     # held over days -4..0 (P&L of day t = pos_t * dy_t)
    trades.append(('auct', idx[i - 5], idx[i], (Y30.iloc[i - 4:i + 1].diff().fillna(Y30.iloc[i - 4] - Y30.iloc[i - 5]).values * 100 * 10)))
m = pd.Series(idx, idx).groupby([idx.year, idx.month]).agg(list)
for days in m:
    if len(days) < 6: continue
    e, x = idx.get_loc(days[-4]), idx.get_loc(days[-1])
    pos5.iloc[e + 1:x + 1] -= 1; cost.iloc[e + 1] += 3.7
    trades.append(('tme', idx[e], idx[x], -(Y5.iloc[e + 1:x + 1].values - Y5.iloc[e:x].values) * 100 * 10))
pnl = pos30 * Y30.diff().fillna(0) * 100 * 10 + pos5 * Y5.diff().fillna(0) * 100 * 10 - cost
CAP = 1150.0
eq = CAP + pnl.cumsum(); dd = eq - eq.cummax()
r12 = pnl.rolling(252).sum()
# worst mark-to-market point inside a trade
mae = [(k, s, np.min(np.concatenate([[0], np.cumsum(p)])) - 3.7, np.sum(p) - 3.7) for k, s, e, p in trades]
M = pd.DataFrame(mae, columns=['leg', 'entry', 'worst_mtm', 'final'])
# bootstrap: resample calendar months of P&L (keeps both legs' timing), 20k one-year paths
mon = pnl.groupby([pnl.index.year, pnl.index.month]).sum().values
rng = np.random.default_rng(7); B = rng.choice(mon, size=(20000, 12)).sum(1)
both = ((pos30 != 0) & (pos5 != 0)).mean()
lines = [f"# M7: daily path risk, yield-futures plan on ~1,150 USD (13 Dec 2026)\n",
         f"Days with a position: auct {(pos30 != 0).mean():.1%}, tme {(pos5 != 0).mean():.1%}, both at once {both:.1%} (max contracts open: {int((pos30.abs() + pos5.abs()).max())})",
         f"Total 2006-26: {pnl.sum():+.0f} USD, {pnl.sum() / (len(idx) / 252):+.0f} USD/yr",
         f"Max account drawdown (fixed 1 contract, start 1,150): {dd.min():.0f} USD = {dd.min() / CAP:.0%} of start; deepest on {dd.idxmin().date()}",
         f"Worst rolling 12 months: {r12.min():.0f} USD ({r12.min() / CAP:.0%}); best {r12.max():+.0f}; share of 12m periods < 0: {(r12.dropna() < 0).mean():.0%}",
         f"Worst single day: {pnl.min():.0f} USD on {pnl.idxmin().date()}",
         f"Worst mark-to-market inside a trade: auct {M[M.leg == 'auct'].worst_mtm.min():.0f}, tme {M[M.leg == 'tme'].worst_mtm.min():.0f} USD (final worst {M.final.min():.0f})",
         f"Trades whose worst point was < -150 USD: {(M.worst_mtm < -150).mean():.1%} ({(M.worst_mtm < -150).sum()} of {len(M)})",
         f"Bootstrap 1-year (20k, resampled months): median {np.median(B):+.0f}, p5 {np.percentile(B, 5):+.0f}, p1 {np.percentile(B, 1):+.0f} USD; "
         f"P(loss > 25% of 1,150) = {(B < -0.25 * CAP).mean():.1%}, P(loss > 50%) = {(B < -0.5 * CAP).mean():.2%}, P(any loss) = {(B < 0).mean():.0%}",
         "", "Margin note: IBKR margin per Micro yield contract is roughly a few hundred USD (check the order preview); with at most "
         "the max contracts above open, 1,150 USD covers margin but a worst trade uses a large share of the buffer.",
         "", "## Per period", ""]
for a, b in [('2006', '2012'), ('2013', '2019'), ('2020', '2026')]:
    p = pnl.loc[a:b]; e2 = CAP + p.cumsum(); d2 = (e2 - e2.cummax()).min()
    lines.append(f"- {a}-{b}: {p.sum() / (len(p) / 252):+.0f} USD/yr, max DD {d2:.0f} USD, daily Sharpe {p.mean() / p.std() * np.sqrt(252):.2f}")
open('m7_path_risk.md', 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))
