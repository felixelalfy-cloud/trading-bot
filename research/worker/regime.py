import pandas as pd, numpy as np
pd.set_option('display.width',200)
for nm in ['TREND-A','TREND11']:
    df=pd.read_pickle(f'/home/claude/work/{nm}.pkl')
    df['half']=np.where(df.y<=2020,'15-20','21-25')
    print('\n==',nm, 'all %.3f'%df.R.mean(), df.groupby('half').R.mean().round(3).to_dict())
    df['vrq']=pd.qcut(df.vr,4,labels=['vr_q1','q2','q3','vr_q4'])
    print(df.groupby(['vrq','half'],observed=True).R.agg(['count','mean']).round(3).unstack())
    df['big']=pd.cut(df.prret.abs(),[0,0.01,0.02,0.03,1],labels=['<1%','1-2%','2-3%','>3%'])
    print(df.groupby('big',observed=True).R.agg(['count','mean']).round(3).T)
    # 2 days after a >3% day
    df['lvlq']=pd.qcut(df.lvl,4,labels=['lvl_q1','q2','q3','lvl_q4'])
    print(df.groupby(['lvlq','half'],observed=True).R.agg(['count','mean']).round(3).unstack())
    print('vr>1.3', df[df.vr>1.3].R.agg(['count','mean']).round(3).to_dict(), 'vr>1.5',df[df.vr>1.5].R.agg(['count','mean']).round(3).to_dict())
