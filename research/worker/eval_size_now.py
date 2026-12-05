"""5 Dec 2026 night: his REAL eval accounts (logged 4 Dec). Pass/breach odds for the remaining ~10 trading days by MNQ count,
bootstrapping his ORB 30 rule (cap-40 stop, 3R, one try/day) from NQ=F 5m last ~60 days (recent view) and with the mean forced to 0R (no-edge view).
$ per trade = R * stop_pts * $2 * MNQ (R already has 1.2 pt cost) - $1.90 commission per MNQ. Static floor $48,000, target $53,000.
Floor check uses the stop loss (intrabar drawdown beyond the stop ignored)."""
import sys, numpy as np, pandas as pd
sys.argv=['x']; import importlib.util
spec=importlib.util.spec_from_file_location('o','research/worker/orb_stopw_recent.py')
src=open('research/worker/orb_stopw_recent.py').read().split("print(f'days")[0]
ns={}; exec(src,ns)
rows=[]
for d in ns['D']:
    q=ns['sim'](ns['BY'][d],d,40)
    rows.append(q)  # None = no trade that day
trades=[q for q in rows if q]
R=np.array([q['R'] for q in trades]); ST=np.array([q['st'] for q in trades])
p_trade=len(trades)/len(rows)
print(f"days {len(rows)} trades {len(trades)} ({p_trade:.0%} of days) avgR {R.mean():+.2f} win {(R>0).mean():.0%} med stop {np.median(ST):.0f}")
rng=np.random.default_rng(5)
def run(bal,ndays,mnq,shift=0.0,N=20000):
    Rs=R-R.mean()+shift if shift is not None else R
    passed=breach=0; end=[]
    for _ in range(N):
        b=bal
        for _d in range(ndays):
            if rng.random()>p_trade: continue
            i=rng.integers(len(Rs)); pnl=Rs[i]*ST[i]*2*mnq-1.9*mnq
            worst=b-ST[i]*2*mnq-1.9*mnq
            if worst<=48000 and pnl<0 and b+pnl<=48000: b=b+pnl; breach+=1; break
            b+=pnl
            if b>=53000: passed+=1; break
        end.append(b)
    return passed/N, breach/N
for name,bal in [('TOF334758',50192.20),('TOF334757',48138.18)]:
    print(f"\n{name} balance {bal:,.0f} room {bal-48000:,.0f} need {53000-bal:,.0f}")
    for m in ([1,2,3,4,5,6] if bal>49000 else [1]):
        a=run(bal,10,m,shift=None); b=run(bal,10,m,shift=0.0)
        print(f"  {m} MNQ (loss/stop ~${40*2*m+1.9*m:.0f}): recent-edge pass {a[0]:.1%} breach {a[1]:.1%} | no-edge pass {b[0]:.1%} breach {b[1]:.1%}")
print("\nTOF334758 larger sizes and window length (fail at window end = same loss as a breach):")
for nd in [8,10,15]:
    for m in [4,6,8,10,12]:
        a=run(50192.20,nd,m,shift=None,N=10000); b=run(50192.20,nd,m,shift=0.0,N=10000)
        print(f"  {nd:2d} days {m:2d} MNQ: recent pass {a[0]:.1%} breach {a[1]:.1%} | no-edge pass {b[0]:.1%} breach {b[1]:.1%}")
