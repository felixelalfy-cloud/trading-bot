import pandas as pd, glob
fs=sorted(glob.glob('NQ_1min_*.parquet')); d=pd.concat([pd.read_parquet(f) for f in fs])
d=d.set_index('timestamp').sort_index(); d.index=d.index.tz_localize('UTC').tz_convert('America/New_York')
r=d.between_time('09:30','15:59')
b=r.resample('5min',label='left',closed='left').agg({'open':'first','high':'max','low':'min','close':'last','volume':'sum'}).dropna()
b=b.between_time('09:30','15:55'); b.to_parquet('nq5_rth.parquet')
full=d.resample('1D').agg({'close':'last'}).dropna()  # not used
print(len(b), b.index[0], b.index[-1])
