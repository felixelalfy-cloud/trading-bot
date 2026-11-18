import yfinance as yf, pandas as pd, numpy as np
T="ARM RDDT CRWV CRCL FIG KLAR CART BIRK RIVN ABNB SNOW DASH UBER LYFT PINS ZM HOOD CAVA ALAB TEM SAIL CHYM GLXY BLSH STUB NIQ ONON KVYO TOST DUOL COUR RBRK LINE VIK MNDY BMBL CPNG AFRM U PLTR ASAN BILL SE CRWD DDOG WORK BYND FIGR GEMI NTSK PATH OSCR".split()
rows=[]
for t in T:
    d=yf.Ticker(t).history(period="max",auto_adjust=False)
    if len(d)<6: continue
    d=d.iloc[:6]
    o1,c1,h1,l1=d.Open.iloc[0],d.Close.iloc[0],d.High.iloc[0],d.Low.iloc[0]
    rows.append(dict(t=t,date=str(d.index[0].date()),d1_oc=100*(c1/o1-1),d1_hi=100*(h1/o1-1),d1_lo=100*(l1/o1-1),
        d2_oc=100*(d.Close.iloc[1]/d.Open.iloc[1]-1),d2_gap=100*(d.Open.iloc[1]/c1-1),c1_c5=100*(d.Close.iloc[4]/c1-1)))
df=pd.DataFrame(rows).sort_values("date"); pd.set_option("display.width",200)
print(df.round(1).to_string(index=False))
print(df.describe().round(1).loc[["count","mean","50%","std"]])
for c in ["d1_oc","d2_oc","c1_c5"]: print(c,"up share",round((df[c]>0).mean(),2))
r=df[df.date>="2023-01-01"]; print("since 2023 n",len(r)); print(r[["d1_oc","d2_oc","c1_c5"]].agg(["mean","median"]).round(1)); print((r[["d1_oc","d2_oc","c1_c5"]]>0).mean().round(2))
