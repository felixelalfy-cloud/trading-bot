import json, numpy as np, pandas as pd
from engine import *
best=json.load(open("best_params.json")); risk=json.load(open("best_risk.json"))
OCT=[d for d in DAYS if d.month==10]
START,TGT,MLL,DLL=50000,3000,2000,1000
tries=[]; trades=[]; k=0
for name in ["ORB","TREND","GAPFADE","VWAPREV","LASTHOUR"]:
    for w in range(10):
        k+=1; win=OCT[w:w+10]; bal=START; peak=START; best_day=0; status=None; why=""; used=0; maxdd=0; nT=nW=nL=0
        for d in win:
            used+=1; floor=min(peak-MLL,START); day_pnl=0
            s=SIG[name](d,best[name])
            if s:
                tr=play(d,s); cushion=bal-floor
                R=min(risk[name], DLL, 0.85*cushion)
                n=int(R/(tr["stop_pts"]*PT))
                n=min(n,50)
                if n>=1:
                    worst=bal - n*tr["mae"]*PT - n*FEE
                    pnl=n*tr["pts"]*PT-n*FEE; nT+=1; nW+=pnl>0; nL+=pnl<=0
                    trades.append(dict(try_no=k,playbook=name,date=str(d),entry_time=tr["entry_t"].strftime("%H:%M"),exit_time=tr["exit_t"].strftime("%H:%M"),
                        side="LONG" if tr["side"]>0 else "SHORT",contracts_MNQ=n,entry=round(tr["entry"],2),exit=round(tr["exit"],2),stop_pts=round(tr["stop_pts"],1),
                        points=round(tr["pts"],2),pnl_usd=round(pnl,2),exit_reason=tr["why"],result="WIN" if pnl>0 else "LOSS"))
                    if worst<=floor:   # intraday breach of the trailing max loss
                        bal=min(bal+pnl,worst); status="FAIL"; why=f"Max Loss Limit hit intraday on {d} (floor ${floor:,.0f})"; day_pnl=pnl
                        maxdd=max(maxdd,peak-bal); break
                    bal+=pnl; day_pnl=pnl
            peak=max(peak,bal); best_day=max(best_day,day_pnl); maxdd=max(maxdd,peak-bal)
            prof=bal-START
            if bal<=floor: status="FAIL"; why=f"Balance at/below Max Loss Limit on {d}"; break
            if prof>=TGT and best_day<=0.5*prof: status="PASS"; why=f"Profit target ${TGT:,} reached with best day {best_day/prof*100:.0f}% of profit"; break
        if status is None:
            prof=bal-START; status="FAIL"
            why=(f"Time: 10 days over, profit ${prof:,.0f} < ${TGT:,}" if prof<TGT else f"Time: target hit but consistency failed (best day {best_day/prof*100:.0f}% > 50%)")
        tries.append(dict(try_no=k,playbook=name,start=str(win[0]),end=str(win[-1]),days_used=used,result=status,reason=why,
            final_balance=round(bal,2),profit=round(bal-START,2),best_day=round(best_day,2),max_drawdown=round(maxdd,2),trades=nT,wins=nW,losses=nL,
            risk_per_trade=risk[name],cost_standard=49+(149 if status=="PASS" else 0),cost_no_activation=95))
T=pd.DataFrame(tries); X=pd.DataFrame(trades); T.to_csv("tries.csv",index=False); X.to_csv("trades.csv",index=False)
print(T.groupby("playbook").agg(passed=("result",lambda s:(s=="PASS").sum()),avg_profit=("profit","mean"),trades=("trades","sum")).round(0))
print("TOTAL passed",(T.result=="PASS").sum(),"/50 | fails:",T[T.result=="FAIL"].reason.str.split(":").str[0].str.split(" on").str[0].value_counts().to_dict())
print("cost standard $%d | no-activation $%d"%(T.cost_standard.sum(),T.cost_no_activation.sum()))
print("all trades:",len(X),"wins",(X.result=="WIN").sum(),"total $%.0f"%X.pnl_usd.sum())
print(T[["try_no","playbook","start","result","profit","reason"]].to_string(index=False))
