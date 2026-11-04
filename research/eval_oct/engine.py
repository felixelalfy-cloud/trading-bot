import pandas as pd, numpy as np
PT=2.0          # MNQ $ per point
FEE=1.40        # $ per MNQ round turn (Topstep/TopstepX commission+exchange approx)
SLIP=0.25       # points slippage per side (1 tick)
raw=pd.read_csv("nq5m.csv",index_col=0); raw.index=pd.to_datetime(raw.index,utc=True).tz_convert("America/New_York")
rth=raw.between_time("09:30","15:55")
DAYS=sorted(set(rth.index.date))
BY={d:rth[rth.index.date==d] for d in DAYS}
DAYS=[d for d in DAYS if len(BY[d])>=70]
def hm(t): return t.strftime("%H:%M")
def prior_atr(d,n=10):
    i=DAYS.index(d); ps=DAYS[max(0,i-n):i]
    return np.mean([BY[p].High.max()-BY[p].Low.min() for p in ps]) if len(ps)>=5 else None
def prev_close(d):
    i=DAYS.index(d); return BY[DAYS[i-1]].Close.iloc[-1] if i>0 else None
def vwap(g):
    tp=(g.High+g.Low+g.Close)/3; v=g.Volume.replace(0,1); return (tp*v).cumsum()/v.cumsum()

# ---------- signals: return (entry_time, side, entry_px, stop_pts, target_pts or None, exit_time_limit) using only data up to entry
def sig_orb(d,p):
    g=BY[d]; orb=g[g.index.strftime("%H:%M")<p["or_end"]]; hi,lo=orb.High.max(),orb.Low.min()
    after=g[g.index.strftime("%H:%M")>=p["or_end"]]
    for i in range(len(after)-1):
        b=after.iloc[i]
        if hm(after.index[i])>=p["last"]: return None
        side= 1 if b.Close>hi else (-1 if b.Close<lo else 0)
        if side:
            t=after.index[i+1]; e=after.Open.iloc[i+1]
            st=min(abs(e-(lo if side>0 else hi)),p["cap"]); st=max(st,10)
            return (t,side,e,st,p["tgt"]*st)
    return None
def sig_trend(d,p):
    g=BY[d]; atr=prior_atr(d); 
    if atr is None: return None
    pre=g[g.index.strftime("%H:%M")<p["at"]]; aft=g[g.index.strftime("%H:%M")>=p["at"]]
    last=pre.Close.iloc[-1]; vw=vwap(pre).iloc[-1]; op=g.Open.iloc[0]; mv=(last/op-1)*100
    side= 1 if (mv>=p["th"] and last>vw) else (-1 if (mv<=-p["th"] and last<vw) else 0)
    if not side: return None
    st=p["stopA"]*atr; return (aft.index[0],side,aft.Open.iloc[0],st,p["tgt"]*st)
def sig_gapfade(d,p):
    g=BY[d]; pc=prev_close(d); atr=prior_atr(d)
    if pc is None or atr is None: return None
    gap=g.Open.iloc[0]-pc
    if abs(gap)<p["min_gap"]*atr: return None
    side=-1 if gap>0 else 1; t=g.index[1]; e=g.Open.iloc[1]
    st=p["stopA"]*atr; tg=abs(e-pc) if p["tgt"]=="fill" else p["tgt"]*st
    if tg<5: return None
    return (t,side,e,st,tg)
def sig_vwaprev(d,p):
    g=BY[d]; atr=prior_atr(d)
    if atr is None: return None
    pre=g[g.index.strftime("%H:%M")<p["at"]]; aft=g[g.index.strftime("%H:%M")>=p["at"]]
    last=pre.Close.iloc[-1]; vw=vwap(pre).iloc[-1]; dev=(last-vw)/atr
    if abs(dev)<p["k"]: return None
    side=-1 if dev>0 else 1; e=aft.Open.iloc[0]; st=p["stopA"]*atr
    return (aft.index[0],side,e,st,abs(e-vw) if p["tgt"]=="vwap" else p["tgt"]*st)
def sig_lasthour(d,p):
    g=BY[d]; atr=prior_atr(d)
    if atr is None: return None
    pre=g[g.index.strftime("%H:%M")<p["at"]]; aft=g[g.index.strftime("%H:%M")>=p["at"]]
    mv=(pre.Close.iloc[-1]/g.Open.iloc[0]-1)*100
    if abs(mv)<p["th"]: return None
    side=1 if mv>0 else -1; st=p["stopA"]*atr
    return (aft.index[0],side,aft.Open.iloc[0],st,None)
SIG={"ORB":sig_orb,"TREND":sig_trend,"GAPFADE":sig_gapfade,"VWAPREV":sig_vwaprev,"LASTHOUR":sig_lasthour}

def play(d,s):
    """simulate one signal on day d. returns dict with points P&L (before costs), exit time, MAE in points"""
    t,side,e,st,tg=s; g=BY[d]; aft=g[g.index>=t]
    e=e+side*SLIP; stop=e-side*st; tgt=e+side*tg if tg else None; mae=0
    for ts,b in aft.iterrows():
        adverse=(e-b.Low) if side>0 else (b.High-e); mae=max(mae,adverse)
        if hm(ts)>="15:55": ex=b.Open; why="time"; break
        if (side>0 and b.Low<=stop) or (side<0 and b.High>=stop): ex=stop; why="stop"; break
        if tgt and ((side>0 and b.High>=tgt) or (side<0 and b.Low<=tgt)): ex=tgt; why="target"; break
    else: ex=aft.Close.iloc[-1]; why="time"; ts=aft.index[-1]
    ex=ex-side*SLIP
    return dict(entry_t=t,exit_t=ts,side=side,entry=e,exit=ex,stop_pts=st,pts=side*(ex-e),mae=min(mae,st+SLIP*2),why=why)
