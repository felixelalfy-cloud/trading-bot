"""No-look-ahead version: bar-by-bar, both trades can be open at once (ORB still open at 11:00 in 28 of 45 cases).
Size uses only what is known at entry: room = realized balance - floor - 150 - open risk of the other trade."""
exec(open("sim5.py").read().split("SIG={")[0])
def day(d,bal,floor,mode):
    g=days[d]; k=D.index(d); atr=np.mean([rng[p] for p in D[max(0,k-10):k]]); t=[ts.strftime("%H:%M") for ts in g.index]
    hi,lo=g.High.iloc[:6].max(),g.Low.iloc[:6].min(); mid=(hi+lo)/2
    o=g.Open.iloc[0]; vw=vwap(g); pos=[]; lost=False; orb_done=False; trend_done=False; open_risk=lambda:sum(abs(p["e"]-p["st"])*PT*p["c"] for p in pos)
    def enter(side,e,st,tg,name,mult=1.0):
        per=abs(e-st)*PT+COST; room=bal-floor-BUF-open_risk()
        c=min(int(RISK*mult//per),int(room//per),MAXC)
        if c>=1: pos.append(dict(n=name,s=side,e=e,st=st,tg=tg,c=c))
    for i in range(len(g)):
        b=g.iloc[i]; tt=t[i]
        # entries at bar open
        if not lost and tt=="11:00" and not trend_done:
            trend_done=True; c_=g.Close.iloc[i-1]; v=vw.iloc[i-1]
            side=1 if (c_>o and c_>v) else (-1 if (c_<o and c_<v) else 0)
            orb_open=any(p["n"]=="ORB" for p in pos)
            if mode=="ydir":
                kk=D.index(d); yd=np.sign(cl[D[kk-1]]-days[D[kk-1]].Open.iloc[0])
                if side!=yd: side=0
            if mode=="profit" and orb_open and pos[0]["s"]*(c_-pos[0]["e"])<=0: side=0
            if mode=="swap" and orb_open:
                p=pos[0]; pnl=p["s"]*(b.Open-p["e"])*PT*p["c"]-COST*p["c"]; bal+=pnl; pos.clear(); lost|=pnl<0
                if lost: side=0
            if side and not (mode=="skip" and orb_open) and not (mode=="same" and orb_open and pos[0]["s"]!=side):
                e=b.Open; st=0.25*atr; enter(side,e,e-side*st,e+side*3*st,"TR",0.5 if (mode=="half" and orb_open) else 1.0)
        if not lost and not orb_done and 6<=i-1<t.index("12:00") :
            cp=g.Close.iloc[i-1]
            if cp>hi or cp<lo:
                orb_done=True; side=1 if cp>hi else -1; e=b.Open
                if abs(e-mid)>=5 and not (mode=="skip" and pos): enter(side,e,mid,e+side*2*abs(e-mid),"ORB")
        # worst-case check this bar (all open at adverse extreme)
        unreal=sum(p["s"]*(((b.Low if p["s"]>0 else b.High) if True else 0)-p["e"])*PT*p["c"] for p in pos)
        unreal=sum(p["s"]*(max(min(b.Low,p["e"]) if p["s"]>0 else p["e"],p["st"]) - p["e"])*PT*p["c"] if p["s"]>0 else p["s"]*(min(max(b.High,p["e"]),p["st"])-p["e"])*PT*p["c"] for p in pos)
        if pos and bal+unreal-COST*sum(p["c"] for p in pos)<=floor: return bal,"BREACH"
        for p in list(pos):
            ex=None
            if (p["s"]>0 and b.Low<=p["st"]) or (p["s"]<0 and b.High>=p["st"]): ex=(min(p["st"],b.Open) if p["s"]>0 else max(p["st"],b.Open))
            elif (p["s"]>0 and b.High>=p["tg"]) or (p["s"]<0 and b.Low<=p["tg"]): ex=p["tg"]
            elif i==len(g)-1: ex=b.Close
            if ex is not None:
                pnl=p["s"]*(ex-p["e"])*PT*p["c"]-COST*p["c"]; bal+=pnl; pos.remove(p); lost|=pnl<0
        if not pos and bal-START>=TARGET: return bal,"PASS"
    return bal,None
def evals2(mode):
    res=[]
    for s0 in range(1,len(D)):
        bal=hic=START; floor=START-DD; out=None; dd=D[s0:s0+W]
        for d in dd:
            bal,out=day(d,bal,floor,mode)
            if out: break
            hic=max(hic,bal); floor=max(floor,min(hic-DD,LOCK))
        if out is None: out="TIMEOUT" if len(dd)==W else "open"
        res.append(out)
    f=[o for o in res if o!="open"]
    return f"{sum(o=='PASS' for o in f)}/{len(f)} pass, {sum(o=='BREACH' for o in f)} breach"
if __name__=="__main__":
    for m,txt in [("both","take TREND11 even if ORB open (full size)"),("half","TREND11 half size if ORB open"),("same","TREND11 only if same direction as open ORB"),("skip","no 2nd trade while one is open"),("ydir","both, TREND11 only in yesterday direction"),("profit","TREND11 only if open ORB is in profit"),("swap","close ORB at 11:00, then TREND11 if no loss")]:
        print(f"{txt:45s}",evals2(m))
