import pandas as pd, glob
fs=sorted(glob.glob('/home/claude/data/NQ_*.parquet'))
x=pd.concat([pd.read_parquet(f) for f in fs]).drop_duplicates('timestamp').set_index('timestamp').sort_index()
x.index=x.index.tz_localize('UTC').tz_convert('America/New_York')
r=x.between_time('09:30','15:59')
b=r.resample('5min',label='left',closed='left').agg({'open':'first','high':'max','low':'min','close':'last','volume':'sum'}).dropna()
b.to_parquet('/home/claude/data/nq5_rth.parquet'); print(len(b), b.index[0], b.index[-1])
