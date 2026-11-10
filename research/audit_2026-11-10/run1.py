from sim import *
rg=np.random.default_rng(7)
starts=D[:-21]
for nm,kw in [('v3s (A<=2x + B<=4x)',dict()),('v2 (no cross filter)',dict(filt=False)),('A only (v3s)',dict(useB=False)),('B only (v3s)',dict(useA=False))]:
    TB=table(**kw)
    for W in (10,21):
        r=eval_sim(TB,starts,W=W); rt=eval_sim(TB,starts,W=W,static=False)
        e=[s for s in starts if s.year<=2020]; l=[s for s in starts if s.year>2020]
        # null: coin flip per day, 300 seeds
        nulls=[]
        for i in range(300):
            fl={d:rg.integers(0,2) for d in TB}; nulls.append(rate(eval_sim(TB,starts,W=W,flips=fl)))
        nulls=np.array(nulls); obs=rate(r)
        # non-overlapping windows -> honest n
        no=eval_sim(TB,starts[::W],W=W); k=(no.out=='PASS').sum(); n=len(no)
        print(f"{nm:22s} W={W}: static pass {obs:.1f}% breach {rate(r,'BREACH'):.1f}% | trailing {rate(rt):.1f}% | 15-20 {rate(eval_sim(TB,e,W=W)):.1f} 21-25 {rate(eval_sim(TB,l,W=W)):.1f} "
              f"| coin-flip null mean {nulls.mean():.1f}% sd {nulls.std():.1f} max {nulls.max():.1f} p={(nulls>=obs).mean():.3f} | non-overlap {k}/{n}={100*k/n:.0f}% | median days to pass {r[r.out=='PASS'].days.median():.0f} | fail avg P&L ${r[r.out!='PASS'].pl.mean():.0f}")
