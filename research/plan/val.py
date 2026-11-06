exec(open("overlap.py").read().split('if __name__')[0])
def seq(d,bal,floor):
    losses=0
    for s in sorted(SIG[d],key=lambda z:z["t"]):
        if losses: continue
        per=abs(s["entry"]-s["stop"])*PT+COST; c=min(int(RISK//per),int((bal-floor-BUF)//per),MAXC)
        if c<1: continue
        p=s["side"]*(s["exit"]-s["entry"])*PT*c-COST*c; bal+=p; losses+=p<0
    return bal
SIG={d:signals(d) for d in D[1:]}
diff=0
for d in D[1:]:
    a=seq(d,50000,48000)-50000; b=day(d,50000,48000,"both")[0]-50000
    ov=any(s["setup"]=="ORB30" and s["t"]<="11:00"<s["te"] for s in SIG[d])
    if abs(a-b)>1: diff+=1; print(d,"overlap" if ov else "NO-OVERLAP","seq %+.0f real %+.0f"%(a,b))
print("days differing",diff)
