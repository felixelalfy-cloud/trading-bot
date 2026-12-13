import json, requests, pandas as pd, io, sys, time
d=json.load(open('research/brute/live_tomorrow.json'))
names=sorted(set(sum([s['symbols'] for s in d['strategies'] if s['id'] in ('pead','peadw')],[])))
out=[]
for n in names:
    for k in range(3):
        try:
            r=requests.post("https://api.finra.org/data/group/otcMarket/name/consolidatedShortInterest",json={"limit":1000,"compareFilters":[{"compareType":"equal","fieldName":"symbolCode","fieldValue":n.replace('-','.')}]},timeout=60)
            if r.status_code==200:
                if r.text.strip(): out.append(pd.read_csv(io.StringIO(r.text)))
                break
        except Exception as e: time.sleep(2)
df=pd.concat(out); df.to_csv('research/mission/short_interest_finra.csv.gz',index=False,compression='gzip')
print(len(df), df.symbolCode.nunique(), df.settlementDate.min(), df.settlementDate.max())
