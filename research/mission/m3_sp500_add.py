"""12 Dec 2026 (worker): S&P 500 addition flow. Data: Wikipedia current constituents with 'Date added' (effective date;
index funds buy at the close of the trading day before). Only names still in the index -> survivorship bias pushes POST-add
returns UP; the pre-add window is less affected. Fixed in advance: excess vs SPY over return days -3..-1 (buy close of day -4,
roughly the first close after the usual ~5-day announcement lag; sell at the close before the effective date) and post +0..+19.
Additions 2005-2026, excluding spin-offs/IPOs with < 30 days of prior data."""
import pandas as pd, numpy as np, yfinance as yf, io
t=pd.read_html(io.StringIO(open('/tmp/claude-0/sp500.html').read()))[0]
t['added']=pd.to_datetime(t['Date added'],errors='coerce'); t=t[(t.added>='2005-01-01')&(t.added<='2026-11-30')]
t['sym']=t.Symbol.str.replace('.','-',regex=False)
px=yf.download(sorted(set(t.sym))+['SPY'],start='2004-06-01',auto_adjust=True,progress=False)['Close']
R=px.pct_change(); X=R.sub(R.SPY,axis=0); idx=R.index
rows=[]
for _,e in t.iterrows():
    if e.sym not in X: continue
    i=idx.searchsorted(e.added)
    if i>=len(idx)-20 or i<30: continue
    x=X[e.sym]
    if x.iloc[i-30:i].isna().sum()>3: continue
    rows.append(dict(sym=e.sym,added=e.added,pre=x.iloc[i-3:i].sum(),pre_long=x.iloc[i-8:i].sum(),post=x.iloc[i:i+20].sum(),post60=x.iloc[i:i+60].sum() if i+60<len(idx) else np.nan))
E=pd.DataFrame(rows).dropna(subset=['pre','post'])
def tt(s): s=s.dropna(); return f"{s.mean()*100:+.2f}% (t {s.mean()/s.std()*np.sqrt(len(s)):.2f}, n {len(s)})"
out=[]
for per,a,b in [('2005-12','2005','2012'),('2013-19','2013','2019'),('2020-26','2020','2026')]:
    s=E[(E.added>=a)&(E.added<str(int(b)+1))]
    out.append(f"| {per} | {tt(s.pre)} | {tt(s.pre_long)} | {tt(s.post)} | {tt(s.post60)} |")
md="# S&P 500 additions (current members only) - excess vs SPY (12 Dec 2026)\n\n| period | days -3..-1 (tradable) | days -8..-1 (incl. announcement jump) | post +0..+19 | post +0..+59 |\n|---|---|---|---|---|\n"+"\n".join(out)+f"\n\nTotal additions used: {len(E)}. Cost for the tradable window: ~0.1% round trip.\n"
print(md); open('m3_sp500_add.md','w').write(md)
# day-by-day profile: is the -3..-1 gain the announcement jump (look-ahead) or steady pre-effective buying?
prof=[]
for _,e in t.iterrows():
    if e.sym not in X: continue
    i=idx.searchsorted(e.added)
    if i>=len(idx)-20 or i<30 or X[e.sym].iloc[i-30:i].isna().sum()>3: continue
    prof.append(dict(yr=e.added.year,**{f"d{k}":X[e.sym].iloc[i+k] for k in range(-8,3)}))
P=pd.DataFrame(prof)
tab=pd.DataFrame({per:P[(P.yr>=a)&(P.yr<=b)].drop(columns='yr').mean()*1e4 for per,a,b in [('2005-12',2005,2012),('2013-19',2013,2019),('2020-26',2020,2026)]}).round(0)
med=pd.DataFrame({per:P[(P.yr>=a)&(P.yr<=b)].drop(columns='yr').median()*1e4 for per,a,b in [('2005-12',2005,2012),('2013-19',2013,2019),('2020-26',2020,2026)]}).round(0)
s="\n## Mean excess per day (bp), day 0 = effective date\n\n"+tab.T.to_markdown()+"\n\n## Median (bp)\n\n"+med.T.to_markdown()+"\n"
print(s); open('m3_sp500_add.md','a').write(s)
