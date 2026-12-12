"""12 Dec 2026 night (Sat): his ORB 30 rule (cap 40, 3R, one try) has lost 11 times in a row (20 Nov-11 Dec), last 20 days -0.76R (P 1.5%).
Two questions, his view = recent first, 10-yr as check:
 A. PERSISTENCE: after a bad run (trailing 15 trades <= -6R / -8R), are the NEXT 10 trades worse than normal? (decides: pause or keep going)
 B. FADE: same trigger, enter the OTHER way at the next open, 40-pt stop, target 1R/2R/3R, exit 15:55 (12:55 half days). Cost 1.2 pts.
    Recent 60d (NQ=F yfinance) and NQ 2015-Jul 2025 (HF 1-min -> 5-min RTH), plus 10-yr FADE only when the ORB run is bad.
"""
import pandas as pd, numpy as np, yfinance as yf
COST = 1.2
def trades(BY, D):
    out = []
    for d in D:
        g = BY[d]; t = g.index.strftime('%H:%M'); o = g[t < '10:00']; a = g[t >= '10:00']
        if len(o) < 5 or len(a) < 10: continue
        hi, lo = o.high.max(), o.low.min(); endt = '15:55' if len(g) >= 70 else '12:55'
        for k in range(len(a) - 1):
            if a.index[k].strftime('%H:%M') >= '11:30': break
            c = a.close.iloc[k]; s = 1 if c > hi else (-1 if c < lo else 0)
            if not s: continue
            e = a.open.iloc[k + 1]; rest = a.iloc[k + 1:]
            def run(side, st, tgR):
                stop = e - side * st; tg = e + side * tgR * st
                for ts, cb in rest.iterrows():
                    if ts.strftime('%H:%M') >= endt: return (side * (cb.open - e) - COST) / st
                    if (side > 0 and cb.low <= stop) or (side < 0 and cb.high >= stop): return (side * (stop - e) - COST) / st
                    if (side > 0 and cb.high >= tg) or (side < 0 and cb.low <= tg): return (side * (tg - e) - COST) / st
                return (side * (a.close.iloc[-1] - e) - COST) / st
            st = max(min(abs(e - (lo if s > 0 else hi)), 40), 10)
            out.append(dict(d=d, orb=run(s, st, 3), f1=run(-s, 40, 1), f2=run(-s, 40, 2), f3=run(-s, 40, 3)))
            break
    return pd.DataFrame(out).set_index('d')
def line(z, lab):
    return f"{lab:34s} n {len(z):4d} | ORB {z.orb.mean():+.2f} | fade1R {z.f1.mean():+.2f} fade2R {z.f2.mean():+.2f} fade3R {z.f3.mean():+.2f}"
# recent
x = yf.download('NQ=F', period='60d', interval='5m', progress=False, auto_adjust=False)
x.columns = [c[0].lower() for c in x.columns]; x.index = x.index.tz_convert('America/New_York')
r = x.between_time('09:30', '15:55'); BYr = {d: g for d, g in r.groupby(r.index.date) if len(g) >= 40}; Dr = sorted(BYr)
R = trades(BYr, Dr)
print(f"RECENT {Dr[0]}..{Dr[-1]}")
print(line(R, 'last 60d all')); print(line(R.iloc[-15:], 'last 15 trades')); print(line(R.iloc[:-15], 'before that'))
# 10-yr
b = pd.read_parquet('/home/claude/data/nq5_rth.parquet')
BY = {d: g for d, g in b.groupby(b.index.date) if len(g) >= 70}; D = sorted(BY)
L = trades(BY, D)
yrs = L.groupby(pd.to_datetime(L.index).year)
print(f"\n10-YR {D[0]}..{D[-1]}"); print(line(L, '10-yr all'))
print('  years fade1R>0: %d/%d, fade2R>0: %d/%d, ORB>0: %d/%d' % ((yrs.f1.mean() > 0).sum(), len(yrs), (yrs.f2.mean() > 0).sum(), len(yrs), (yrs.orb.mean() > 0).sum(), len(yrs)))
trail = L.orb.rolling(15).sum().shift(1)          # ORB result of the 15 trades BEFORE this one (known at entry)
nxt = L.orb[::-1].rolling(10).mean()[::-1]        # mean of this + next 9 trades
for thr in [-4, -6, -8]:
    m = trail <= thr
    print(line(L[m], f'after trailing15 <= {thr}R (10-yr)') + f" | next10 ORB avg {nxt[m].mean():+.2f} vs all {nxt.mean():+.2f} | days {m.sum()} episodes~{(m & ~m.shift(1, fill_value=False)).sum()}")
m = trail > -4; print(line(L[m], 'trailing15 > -4R (10-yr)'))
# streaks of >= 8 losses in a row: what came next
lose = (L.orb < 0).astype(int); run_ = lose.groupby((lose != lose.shift()).cumsum()).cumsum() * lose
after = run_.shift(1) >= 8
print(line(L[after], 'after >= 8 losses in a row (10-yr)'))
L.to_csv('research/worker/orb_streak_fade_10y.csv'); R.to_csv('research/worker/orb_streak_fade_recent.csv')
