# 15 Nov: bold vs fixed on fresh NQ=F 5m (yfinance, last ~60 days), 10-day windows, entry 10:30, stop 0.25*ATR10.
import yfinance as yf, pandas as pd, numpy as np, sys
sys.argv=['x']; exec(open('research/worker/bold2.py').read().split('for at in')[0].replace("b=pd.read_parquet('/home/claude/data/nq5_rth.parquet')","b=FR"),
 {**globals(),'FR':None}) if False else None
x=yf.download('NQ=F',period='60d',interval='5m',progress=False,auto_adjust=False)
x.columns=[c[0].lower() for c in x.columns]; x.index=x.index.tz_convert('America/New_York')
b=x.between_time('09:30','15:55')[['open','high','low','close']].copy()
b.to_parquet('/home/claude/data/fresh5.parquet')
src=open('research/worker/bold2.py').read().split('for at in')[0].replace('/home/claude/data/nq5_rth.parquet','/home/claude/data/fresh5.parquet')
exec(src)
P=prep('10:30'); D=sorted(P); print(len(D),D[0],D[-1])
st=D[:-10]
for dirm,seeds in (('coin',range(20)),('mom',range(1))):
    for W in (10,):
        f=np.mean([sim(P,D,st,W,'fixed',750,2.0,s,0.25,dirm) for s in seeds]); bo=np.mean([sim(P,D,st,W,'bold',1500,0,s,0.25,dirm) for s in seeds])
        print(dirm,W,'starts',len(st),'fixed',round(f,1),'bold',round(bo,1))
print('ATR10 now',round(atr[D[-1]],0))
