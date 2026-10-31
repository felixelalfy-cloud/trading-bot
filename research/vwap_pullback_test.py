# TEST B - the EXACT v0/v1 pullback setup from tools/nq_log.py, run over all ~60 days of 5-min data.
# sim() below is copied verbatim from tools/nq_log.py (up to 4 trades/day, stop after 2 losses,
# cost 1 pt/RT, 12:00 close). Only the day loop differs: every finished day instead of only new ones,
# and the news list covers the whole sample. An extra "first trade only" line applies the
# max-1-trade-per-day rule. 1-hour cross-check is NOT possible: the setup needs 5-min bars
# (EMA20 on 5m, >= 26 bars between 09:30 and 11:55) - nq_log itself would reject every hourly day.
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
import pandas as pd
from intraday_common import load, report, NEWS

OUT = "research/vwap_pullback_results.txt"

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

d = load("5m", "60d")
d['E'] = d.Close.ewm(span=20, adjust=False).mean()
now = pd.Timestamp.now(tz='America/New_York')
res = {"v0": [], "v1": []}; days = []
for day, g in d.groupby(d.index.date):
    ds = str(day)
    if pd.Timestamp(ds, tz='America/New_York') + pd.Timedelta(hours=12, minutes=5) > now: continue
    s = g.between_time('09:30', '11:55').copy()
    if len(s) < 26 or s.Volume.sum() == 0: continue
    if ds in NEWS: continue
    tp = (s.High+s.Low+s.Close)/3; s['V'] = (tp*s.Volume).cumsum()/s.Volume.cumsum()
    b = s.reset_index(); b = b.rename(columns={b.columns[0]: 'TS'})
    days.append(ds)
    for v, calm in (("v0", None), ("v1", 0.75)):
        for k, t in enumerate(sim(b, calm)["trades"]):
            res[v].append(dict(date=ds, n=k, R_net=t["R_net"], usd=t["usd_1MNQ"]))

lines = [f"NQ=F 5-min {d.index[0].date()} to {d.index[-1].date()}, {len(days)} tradable days "
         f"(FOMC/CPI/NFP skipped). Logic = tools/nq_log.py sim(), cost 1 pt/RT, $ = 1 MNQ.", ""]
for v, label in (("v0", "v0 original"), ("v1", "v1 calm-day (range <= 0.75%)")):
    tr = pd.DataFrame(res[v])
    lines += report(f"{label} - exact nq_log rules (up to 4/day)", tr, days)
    lines += report(f"{label} - first trade of the day only", tr[tr.n == 0] if len(tr) else tr, days)
lines += ["1-hour cross-check: not applicable (setup is defined on 5-min bars; see header)."]
txt = "\n".join(lines); print(txt); open(OUT, "w").write(txt + "\n")
