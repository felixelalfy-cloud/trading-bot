"""Eval + funded simulation on the audit trade table. Static $48,000 floor (eval), integer MNQ, room-$150 size rule,
done after first loss, TREND11 skipped if TREND-A already lost. Null model: same days/times/stops, coin-flip direction PER DAY."""
import pandas as pd, numpy as np, pickle, sys
T = pd.read_pickle('/home/claude/audit/T.pkl'); D = pickle.load(open('/home/claude/audit/D.pkl', 'rb'))
def table(filt=True, useB=True, useA=True):
    q = T[T.ok] if filt else T
    A = q[q.s == 'A'].set_index('d') if useA else q.iloc[:0].set_index('d'); B = q[q.s == 'B'].set_index('d') if useB else q.iloc[:0].set_index('d')
    out = {}
    for d in D:
        a = A.loc[d] if d in A.index else None; b = B.loc[d] if d in B.index else None
        if a is not None or b is not None: out[d] = (a, b)
    return out
def nsize(risk, stop, room, cap=30, buf=150):
    n = min(cap, int(risk // (PT * stop)))
    while n > 0 and n * PT * stop > room - buf: n -= 1
    return n
PT = 2.0
def day_pnl(rec, bal, floor, risk, flip=False, cap=30, riskB=None, daycap=None):
    """Returns the day's P&L in $. flip=True trades against the rule (both setups, same day-level coin)."""
    a, b = rec; riskB = riskB or risk; lab = 'a' if flip else 'w'; pnl = 0.0; room = bal - floor; openrisk = 0.0; used = 0
    if a is not None:
        na = nsize(risk, a.stop, room, cap)
        if na > 0:
            pa = na * PT * a['pts_' + lab]; pnl += pa
            if a['xt_' + lab] < '11:00':
                if pa < 0: b = None
                room = bal + pa - floor
            else: openrisk = na * PT * a.stop; used = na
    if b is not None:
        nb = nsize(riskB, b.stop, room - openrisk, cap - used)
        if nb > 0: pnl += nb * PT * b['pts_' + lab]
    return pnl
def eval_sim(TB, starts, risk=750, W=21, static=True, flips=None, riskB=None):
    res = []
    for s in starts:
        k = D.index(s); bal, hic, floor = 50000.0, 50000.0, 48000.0; out = 'TIMEOUT'; nd = 0
        for d in D[k:k + W]:
            nd += 1
            if d in TB:
                bal += day_pnl(TB[d], bal, floor, risk, flip=bool(flips[d]) if flips is not None else False, riskB=riskB)
            if bal <= floor: out = 'BREACH'; break
            if bal - 50000 >= 3000: out = 'PASS'; break
            if not static: hic = max(hic, bal); floor = max(floor, min(hic - 2000, 50100))
        res.append((out, nd, bal - 50000))
    r = pd.DataFrame(res, columns=['out', 'days', 'pl']); return r
def rate(r, w='PASS'): return 100 * (r.out == w).mean()
def funded_sim(TB, starts, risk=500, H=60, flips=None, riskB=None, target_first=True, daycap=None, lockA=False):
    """Funded Elite ACCESS 50K. EOD trailing $2,000 on closing balance, locks at $50,100. DLL $1,000 soft (day stops: our plan already stops
    after the first loss). Scaling: 10 micros until EOD profit >= $1,500, 20 until >= $2,000, then 30. Payout: balance >= $52,500, 5 days >= $250
    in the cycle, best day <= 40% of cycle profit, request = min(1500, profit above the $2,000 buffer) >= $500; 90% split;
    from payout 2: >= 50% of the request from profit made since the last payout. Returns list of dict per start."""
    out = []
    for s in starts:
        k = D.index(s); bal = 50000.0; hic = 50000.0; floor = 48000.0; cyc = []; pays = []; dead = None; base = 50000.0
        for j, d in enumerate(D[k:k + H]):
            prof = bal - 50000; cap = 10 if prof < 1500 else (20 if prof < 2000 else 30)
            p = 0.0
            if d in TB:
                p = day_pnl(TB[d], bal, floor, risk, flip=bool(flips[d]) if flips is not None else False, cap=cap, riskB=riskB)
                if daycap is not None and p > daycap: p = daycap          # he closes the day at a profit cap (approximation)
            bal += p; cyc.append(p)
            if bal <= floor: dead = j + 1; break
            hic = max(hic, bal); floor = max(floor, min(hic - 2000, 50100))
            tot = sum(cyc); best = max(cyc) if cyc else 0; good = sum(1 for z in cyc if z >= 250)
            avail = bal - 52000
            if bal >= 52500 and good >= 5 and tot > 0 and best <= 0.4 * tot and avail >= 500:
                req = min(1500.0, avail)
                if pays and tot < 0.5 * req: continue
                pays.append((j + 1, req)); bal -= req; cyc = []
        out.append(dict(n=len(pays), first=pays[0][0] if pays else None, gross=sum(q for _, q in pays), dead=dead, end=bal - 50000))
    return pd.DataFrame(out)
