from sim import *
import sim
TB=table()
# "today's granularity": every stop rescaled to 154 pts (ATR10 616) so sizes are 1-2 MNQ like now
TBg={}
for d,(a,b) in TB.items():
    def sc(r):
        if r is None: return None
        r=r.copy(); f=154.0/r.stop
        for c in ('pts_w','pts_a'): r[c]=r[c]*f
        r['stop']=154.0; return r
    TBg[d]=(sc(a),sc(b))
starts=D[:-90]
print('EVAL static, 21 trading days, by risk (historical sizing | today granularity 154-pt stop):')
for risk in (500,625,750,1000,1250):
    r=eval_sim(TB,starts,risk=risk,W=21); g=eval_sim(TBg,starts,risk=risk,W=21); g10=eval_sim(TBg,starts,risk=risk,W=10)
    print(f"  risk ${risk}: pass {rate(r):.1f}% | today-gran 21d pass {rate(g):.1f}% breach {rate(g,'BREACH'):.1f}% | today-gran 10d {rate(g10):.1f}%")
print('\nFUNDED 50K, 60 trading days after funding, all start days:')
for tbname,tb in (('hist',TB),('today-gran',TBg)):
  for risk,kw in [(300,{}),(400,{}),(500,{}),(500,dict(daycap=1000)),(616,{}),(616,dict(daycap=1000)),(750,{}),(750,dict(daycap=1000)),(400,dict(riskB=250))]:
    f=funded_sim(tb,starts,risk=risk,H=60,**kw)
    print(f"  {tbname:10s} risk ${risk} {str(kw):22s}: >=1 payout {100*(f.n>=1).mean():.1f}% | avg #payouts {f.n.mean():.2f} | avg gross paid ${f.gross.mean():.0f} (net 90% ${0.9*f.gross.mean():.0f}) | breached {100*f.dead.notna().mean():.1f}% | median day of 1st payout {f['first'].median()}")
# coin-flip null for funded
rg=np.random.default_rng(3); res=[]
for i in range(40):
    fl={d:rg.integers(0,2) for d in TB}; f=funded_sim(TBg,starts,risk=500,H=60,flips=fl); res.append((100*(f.n>=1).mean(),f.gross.mean()))
res=np.array(res); print(f"  coin-flip null (today-gran, $500): >=1 payout {res[:,0].mean():.1f}% (sd {res[:,0].std():.1f}), avg gross ${res[:,1].mean():.0f}")
# chained EV: eval (21d, $750) -> funded (60d) with funded risk options
print('\nCHAINED EV per ONE eval account (eval $750 risk today-gran, activation $141.75, 90% split):')
for frisk,kw in [(400,{}),(500,{}),(500,dict(daycap=1000)),(616,{}),(750,{})]:
    ev=[];pp=[];pay=[]
    ss=D[:-90]
    r=eval_sim(TBg,ss,risk=750,W=21)
    for s,(o,nd) in zip(ss,zip(r.out,r.days)):
        if o!='PASS': ev.append(0.0); continue
        k=D.index(s)+nd
        f=funded_sim(TBg,[D[k]],risk=frisk,H=60,**kw).iloc[0]
        ev.append(0.9*f.gross-141.75); pay.append(f.n>=1)
    ev=np.array(ev); print(f"  funded risk ${frisk} {str(kw):18s}: P(pass) {rate(r):.1f}% | P(>=1 payout | funded) {100*np.mean(pay):.1f}% | P(any payout) per account {100*np.mean(pay)*rate(r)/100:.1f}% | EV after activation ${ev.mean():.0f} per account (before the $39)")
