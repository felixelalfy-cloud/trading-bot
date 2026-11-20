import pandas as pd, numpy as np
d=pd.read_pickle('/tmp/px.pkl')['Close'].dropna(subset=['QQQ'])
def run(sym, variant):
    c=d[sym].dropna(); 
    hl=None
    import yfinance as yf
    return c
