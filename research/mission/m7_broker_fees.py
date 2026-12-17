"""17 Dec 2026 (worker, run O): option D (frozen rule, tools/optd_shadow.py) at a 1,000 EUR start - what the broker costs per year.
Fee schedules (web-checked 17 Dec 2026, justETF broker pages, retrieved Oct 2026; Felix must re-check before acting):
- IBKR (current account): Xetra ETF ~1.40 EUR per order all-in (0.05%, min 1.25 + venue fees, as in optd_ticket.py). The money
  market leg must be an ETF (XEON): IBKR pays no interest on the first 10k of cash -> every rebalance also trades XEON.
- Trade Republic: 1 EUR per order, fractions allowed, cash earns interest (2.25% at fetch time) -> money-market leg = plain cash,
  no XEON orders.
- Scalable FREE: 0.99 EUR per order; ETFs of partner issuers (Amundi, iShares, Vanguard, Xtrackers) free from 250 EUR order size;
  gold ETC (not a partner product) 0.99; cash earns interest -> no money-market orders.
Proxy returns (QQQ/TLT/GLD/SHY in USD; cash = SHY return for every broker, so only fees differ). Spread 0.05% on traded weight."""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(H)), 'tools'))
import optd_shadow as od
px = od.download(['QQQ', 'TLT', 'GLD', 'SHY'], start='2005-01-01')
T = od.weights(px); R = px.pct_change().fillna(0)

def sim(broker, acct0=1000.0, band=0.10, spread=0.0005):
    held = None; eq = acct0; fees = {}; orders = {}; prev = None; curve = {}
    days = px.index; Tset = set(T.index)
    w_now = None
    for d in days:
        if w_now is not None:
            eq *= 1 + float((w_now * R.loc[d, w_now.index]).sum())
        if d in Tset:
            w = T.loc[d]
            if held is None: new = w.copy(); legs = [s for s in w.index if w[s] > 0]
            else:
                ch = (w - held).abs() > band; ch['SHY'] = False
                new = held.copy(); new[ch] = w[ch]; new['SHY'] = max(0.0, 1 - new.drop('SHY').sum())
                legs = [s for s in new.index if abs(new[s] - held[s]) > 1e-9] if ch.any() else []
            f = 0.0; n = 0
            for s in legs:
                val = abs(new[s] - (held[s] if held is not None else 0)) * eq
                if broker == 'IBKR': f += max(1.25, 0.0005 * val) + 0.15; n += 1
                elif s == 'SHY': continue                     # cash at the neo-brokers: no order
                elif broker == 'TradeRepublic': f += 1.0; n += 1
                elif broker == 'ScalableFREE': f += 0.0 if (s != 'GLD' and val >= 250) else 0.99; n += 1
            tw = sum(abs(new[s] - (held[s] if held is not None else 0)) for s in legs if not (broker != 'IBKR' and s == 'SHY'))
            eq -= f + tw * eq * spread
            fees[d.year] = fees.get(d.year, 0) + f; orders[d.year] = orders.get(d.year, 0) + n
            held = new; w_now = new
        curve[d] = eq
    c = pd.Series(curve); r = c.pct_change().dropna()
    return c, pd.Series(fees), pd.Series(orders)

rows = []; yr = {}
for b in ['IBKR', 'TradeRepublic', 'ScalableFREE']:
    c, f, o = sim(b)
    c = c.loc['2006':]; f = f.loc[2006:]; o = o.loc[2006:]
    r = c.pct_change().dropna(); n = len(r) / 252
    cagr = (c.iloc[-1] / c.iloc[0]) ** (1 / n) - 1
    rows.append(dict(broker=b, cagr_pct=round(cagr * 100, 2), sharpe=round(r.mean() / r.std() * np.sqrt(252), 2),
                     orders_per_yr=round(o.sum() / n, 1), fees_eur_per_yr=round(f.sum() / n, 2),
                     fees_2026=round(f.get(2026, 0), 2), end_eur=round(c.iloc[-1])))
    yr[b] = f
df = pd.DataFrame(rows)
out = ['# Option D: broker cost comparison (1,000 EUR start, 2006-2026, proxies)\n', __doc__.split('\n', 1)[1], '', df.to_markdown(index=False), '',
       '## Fees per year (EUR)', pd.DataFrame(yr).round(2).T.to_markdown(), '']
txt = '\n'.join(out); print(txt); open(os.path.join(H, 'm7_broker_fees.md'), 'w').write(txt + '\n')
