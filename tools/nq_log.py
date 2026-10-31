# NQ paper log (v0 vs v1 pullback setup) - runs FREE on GitHub Actions, no Claude needed.
# Logs every finished day >= 2026-10-28 into state/nq_log.json (+ running summary). Never trades.
import json, os, yfinance as yf, pandas as pd
NEWS = {"2026-10-28","2026-11-06","2026-11-10","2026-12-04","2026-12-09","2026-12-10"}  # FOMC/NFP/CPI: no trading
F = "state/nq_log.json"
d = yf.download('NQ=F', period='10d', interval='5m', progress=False)
d.columns = [c[0] if isinstance(c, tuple) else c for c in d.columns]
d.index = d.index.tz_convert('America/New_York')
d['E'] = d.Close.ewm(span=20, adjust=False).mean()
now = pd.Timestamp.now(tz='America/New_York')
def sim(b, calm):
    trades=[]; losses=0; i=3
    while i<len(b) and len(trades)<4 and losses<2:
        t=b.TS[i].strftime('%H:%M')
        if t<'09:45': i+=1; continue
        if t>'11:25': break
        e,v=b.E[i],b.V[i]; o,h,l,c=b.Open[i],b.High[i],b.Low[i],b.Close[i]; direc=None
        if e>v and e>b.E[i-3] and l<=e+2 and l>=v-5 and c>e and c>o: direc='LONG'; stop=l-2
        elif e<v and e<b.E[i-3] and h>=e-2 and h<=v+5 and c<e and c<o: direc='SHORT'; stop=h+2
        if not direc: i+=1; continue
        risk=abs(c-stop)
        if risk>40 or risk<5: i+=1; continue
        rng=(b.High[:i+1].max()-b.Low[:i+1].min())/c*100
        if calm is not None and rng>calm: i+=1; continue
        tgt=c+2*risk if direc=='LONG' else c-2*risk; res=None; j=i+1; how='12:00 close'
        while j<len(b):
            H,L=b.High[j],b.Low[j]
            if (direc=='LONG' and L<=stop) or (direc=='SHORT' and H>=stop): res=-1.0; how='stop'; break
            if (direc=='LONG' and H>=tgt) or (direc=='SHORT' and L<=tgt): res=2.0; how='target'; break
            j+=1
        if res is None: ex=b.Close[len(b)-1]; res=((ex-c) if direc=='LONG' else (c-ex))/risk; j=len(b)-1
        net=round(res-1.0/risk,2)
        trades.append(dict(time=t,dir=direc,entry=round(float(c),2),stop=round(float(stop),2),exit=how,R=round(float(res),2),R_net=float(net),usd_1MNQ=round(float(net*risk*2))))
        losses+=res<0; i=j+1
    return dict(trades=trades, day_R=round(sum(x['R_net'] for x in trades),2))
log = json.load(open(F)) if os.path.exists(F) else {"days": {}}
for day, g in d.groupby(d.index.date):
    ds = str(day)
    if ds < "2026-10-28" or ds in log["days"]: continue
    if pd.Timestamp(ds, tz='America/New_York') + pd.Timedelta(hours=12, minutes=5) > now: continue
    s = g.between_time('09:30', '11:55').copy()
    if len(s) < 26 or s.Volume.sum() == 0: continue
    if ds in NEWS: log["days"][ds] = {"status": "news day - no trading"}; continue
    tp = (s.High+s.Low+s.Close)/3; s['V'] = (tp*s.Volume).cumsum()/s.Volume.cumsum()
    b = s.reset_index(); b = b.rename(columns={b.columns[0]: 'TS'})
    log["days"][ds] = {"status": "ok", "v0": sim(b, None), "v1": sim(b, 0.75)}
summ = {}
for v in ("v0", "v1"):
    tr = [t for x in log["days"].values() if x.get("status") == "ok" for t in x[v]["trades"]]
    summ[v] = dict(trades=len(tr), win_rate=round(sum(t["R_net"] > 0 for t in tr)/len(tr), 2) if tr else None,
                   total_R=round(sum(t["R_net"] for t in tr), 2), total_usd_1MNQ=sum(t["usd_1MNQ"] for t in tr))
log["summary"] = summ; log["updated_ny"] = now.strftime("%Y-%m-%d %H:%M")
json.dump(log, open(F, "w"), indent=1); print(json.dumps(summ))
