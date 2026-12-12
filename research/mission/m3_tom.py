"""M3: turn-of-month (TOM) on SPY/QQQ/TLT/IWM. Fixed window chosen in advance from the literature
(Lakonishok-Smidt / Ariel): hold from the close of trading day -2 (2nd last of the month) to the close of day +3.
(GLD TOM already runs in the engine; this checks equities/bonds.) Costs per side: 0.03% (Alpaca) and 0.10% (small IBKR).
Train 2005-15, test 2016-26. Long-only, cash otherwise."""
import numpy as np, pandas as pd
exec(open('m3_lowturnover.py').read().split("TRAIN, TEST =")[0].replace("SYMS = ['QQQ', 'SPY', 'TLT', 'GLD', 'IEF', 'SHY', 'SMH', 'XLK']", "SYMS = ['QQQ', 'SPY', 'TLT', 'GLD', 'IEF', 'SHY', 'SMH', 'XLK']"))
from tabulate import tabulate
TRAIN, TEST = ('2005-01-01', '2015-12-31'), ('2016-01-01', '2026-12-11')
idx = C.index; per = idx.to_period('M')
pos_from_end = pd.Series(idx, index=idx).groupby(per).cumcount(ascending=False)   # 0 = last day
pos_from_start = pd.Series(idx, index=idx).groupby(per).cumcount() + 1            # 1 = first day
# hold over the NEXT day's return if today is day -2 (pos_from_end==1) ... day +2 -> captures returns of day -1..+3
hold = (pos_from_end <= 1) | (pos_from_start <= 2)
# but the last day of the month is pos_from_end==0 and also counted; first two days of the month -> returns of day +2,+3
out = []
for s in ['SPY', 'QQQ', 'IWM' if 'IWM' in C else 'XLK', 'TLT']:
    nxt = C[s].pct_change().shift(-1)
    entry = hold & ~hold.shift(1, fill_value=False); exit_ = hold & ~hold.shift(-1, fill_value=False)
    for cost in (0.0003, 0.001):
        r = nxt.where(hold, 0.0) - cost * (entry.astype(float) + exit_.astype(float))
        for p, lab in [(TRAIN, 'TRAIN'), (TEST, 'TEST')]:
            st = stats(r, f'TOM {s}', p); st.update(period=lab, cost=cost*100,
                expo=round(hold.loc[p[0]:p[1]].mean()*100, 1))
            # compare: same symbol non-TOM days mean daily return
            rr = nxt.loc[p[0]:p[1]]; h = hold.loc[p[0]:p[1]]
            st['tom_bp/day'] = round(rr[h].mean()*1e4, 1); st['other_bp/day'] = round(rr[~h].mean()*1e4, 1)
            out.append(st)
md = ['# M3 turn-of-month (day -1..+3 returns), long only, cash otherwise\n', tabulate(out, headers='keys', tablefmt='pipe')]
open('m3_tom.md', 'w').write('\n'.join(md) + '\n'); print('\n'.join(md))
