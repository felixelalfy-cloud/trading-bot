# 14 Nov 2026: out-of-sample check of TREND-A (v2 rule) after the HF data ends (Jul 2025), using 1h bars (QQQ/SPY, 9:30-aligned).
# Step 1 calibrates the 1h approximation against the exact 5-min rule on NQ 2015-2025.
import pandas as pd, numpy as np
COSTF = 1.5/20000  # 1.5 NQ pts as a fraction of price
def days_of(b):
    return {d: g for d, g in b.groupby(b.index.date)}
def exact5(b):
    D = days_of(b); D = {d: g for d, g in D.items() if len(g) >= 70}; K = sorted(D); rng = {d: (D[d].high.max()-D[d].low.min())/D[d].open.iloc[0] for d in K}; out = {}
    for k, d in enumerate(K):
        if k < 10: continue
        g = D[d]; t = list(g.index.strftime('%H:%M'))
        if '10:30' not in t: continue
        i = t.index('10:30'); o = g.open.iloc[0]; c = g.close.iloc[i-1]
        tp = (g.high+g.low+g.close)/3; v = g.volume.replace(0, 1); vw = ((tp*v).cumsum()/v.cumsum()).iloc[i-1]; mv = c/o-1
        side = 1 if (mv >= .004 and c > vw) else (-1 if (mv <= -.004 and c < vw) else 0)
        if not side: continue
        e = g.open.iloc[i]; s = .25*np.mean([rng[p] for p in K[k-10:k]])*e; st = e-side*s; tg = e+side*2*s; ex = None
        for j in range(i, len(g)):
            bb = g.iloc[j]
            if (side > 0 and bb.low <= st) or (side < 0 and bb.high >= st): ex = st; break
            if (side > 0 and bb.high >= tg) or (side < 0 and bb.low <= tg): ex = tg; break
        if ex is None: ex = g.close.iloc[-1]
        out[d] = (side, (side*(ex-e)-COSTF*e)/s)
    return out
def approx1h(h, optimistic=False):
    D = days_of(h); K = [d for d in sorted(D) if len(D[d]) >= 6 and D[d].index[0].strftime('%H:%M') == '09:30']
    rng = {d: (D[d].high.max()-D[d].low.min())/D[d].open.iloc[0] for d in K}; out = {}
    for k, d in enumerate(K):
        if k < 10: continue
        g = D[d]; f = g.iloc[0]; o = f.open; c = f.close; vw = (f.high+f.low+f.close)/3; mv = c/o-1
        side = 1 if (mv >= .004 and c > vw) else (-1 if (mv <= -.004 and c < vw) else 0)
        if not side: continue
        e = g.open.iloc[1]; s = .25*np.mean([rng[p] for p in K[k-10:k]])*e; st = e-side*s; tg = e+side*2*s; ex = None
        for j in range(1, len(g)):
            bb = g.iloc[j]; hs = (side > 0 and bb.low <= st) or (side < 0 and bb.high >= st); ht = (side > 0 and bb.high >= tg) or (side < 0 and bb.low <= tg)
            if hs and ht: ex = tg if optimistic else st; break
            if hs: ex = st; break
            if ht: ex = tg; break
        if ex is None: ex = g.close.iloc[-1]
        out[d] = (side, (side*(ex-e)-COSTF*e)/s)
    return out
def summ(name, r):
    if not r: print(name, 'n 0'); return
    R = np.array([v[1] for v in r.values()]); yrs = pd.Series(R, index=pd.to_datetime(list(r.keys()))).groupby(lambda x: x.year).mean()
    print(f"{name:42s} n {len(R):4d} meanR {R.mean():+.3f} t {R.mean()/R.std()*np.sqrt(len(R)):+.2f} win {np.mean(R>0)*100:.0f}% | yrs+ {int((yrs>0).sum())}/{len(yrs)} " + ' '.join(f"{y}:{m:+.2f}" for y, m in yrs.items()))
nq5 = pd.read_parquet('/home/claude/data/nq5_rth.parquet')
nq1h = nq5.resample('60min', origin='start_day', offset='30min').agg({'open':'first','high':'max','low':'min','close':'last','volume':'sum'}).dropna()
nq1h = nq1h.between_time('09:30', '15:30')
ex = exact5(nq5); ap = approx1h(nq1h); apo = approx1h(nq1h, True)
summ('NQ exact 5m 2015-25', ex); summ('NQ 1h approx (conservative) 2015-25', ap); summ('NQ 1h approx (optimistic) 2015-25', apo)
both = [d for d in ex if d in ap]; print('signal overlap: exact', len(ex), 'approx', len(ap), 'both', len(both), 'same side', sum(ex[d][0] == ap[d][0] for d in both),
      'corr R %.2f' % np.corrcoef([ex[d][1] for d in both], [ap[d][1] for d in both])[0, 1])
cut = pd.Timestamp('2025-07-25').date()
for tk in ['QQQ', 'SPY']:
    h = pd.read_parquet(f'/home/claude/data/{tk}_1h.parquet'); h.columns = [c.lower() for c in h.columns]
    for opt in (False, True):
        a = approx1h(h, opt); lab = 'opt' if opt else 'cons'
        summ(f'{tk} 1h {lab} IN  Dec23-Jul25', {d: v for d, v in a.items() if d < cut})
        summ(f'{tk} 1h {lab} OOS Jul25-Nov26', {d: v for d, v in a.items() if d >= cut})
    if tk == 'QQQ':
        a = approx1h(h); ins = {d: v for d, v in a.items() if d < cut}; ov = [d for d in ins if d in ex]
        print('QQQ vs NQ exact same days: n', len(ov), 'same side', sum(ins[d][0] == ex[d][0] for d in ov), 'corr %.2f' % np.corrcoef([ins[d][1] for d in ov], [ex[d][1] for d in ov])[0, 1])
        summ('NQ exact, same window Dec23-Jul25', {d: v for d, v in ex.items() if d >= pd.Timestamp('2023-12-18').date()})
        oos = {d: v for d, v in a.items() if d >= cut}; s = pd.Series({pd.Timestamp(d): v[1] for d, v in oos.items()})
        print('QQQ OOS by quarter:', s.groupby(s.index.to_period('Q')).agg(['count', 'mean']).round(2).to_dict('index'))
print('--- detail')
h = pd.read_parquet('/home/claude/data/QQQ_1h.parquet'); h.columns = [c.lower() for c in h.columns]; a = approx1h(h)
s = pd.Series({pd.Timestamp(d): v[1] for d, v in a.items()})
for lab, m in [('IN Dec23-Jul25', s.index < '2025-07-25'), ('OOS Jul25-Dec25', (s.index >= '2025-07-25') & (s.index < '2026-01-01')), ('OOS 2026', s.index >= '2026-01-01'), ('OOS all', s.index >= '2025-07-25')]:
    x = s[m]; print(f"{lab:18s} n {len(x)} mean {x.mean():+.3f} sd {x.std():.2f} se {x.std()/np.sqrt(len(x)):.3f}")
# side split OOS
sd = pd.Series({pd.Timestamp(d): v[0] for d, v in a.items()}); m = s.index >= '2025-07-25'
print('OOS long', s[m & (sd > 0)].agg(['count', 'mean']).round(3).to_dict(), 'short', s[m & (sd < 0)].agg(['count', 'mean']).round(3).to_dict())
