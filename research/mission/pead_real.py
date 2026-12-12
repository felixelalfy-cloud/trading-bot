"""PEAD with REAL earnings dates (yfinance get_earnings_dates, back to ~2003).
Event: reaction day gap >= G% (open vs prev close), close > open (held), EPS surprise > 0.
Entry: reaction-day close. Exit: H trading days later. Measure: return minus SPY, minus cost.
Universe: ~110 US large caps incl. many that later did badly (to reduce survivorship)."""
import sys, time, pickle, os, pandas as pd, numpy as np, yfinance as yf
U = ("AAPL MSFT AMZN GOOGL META NVDA TSLA AVGO ORCL ADBE CRM INTC CSCO IBM QCOM TXN AMD MU AMAT LRCX KLAC NFLX "
     "JPM BAC C WFC GS MS AXP USB PNC COF MET AIG PRU BK SCHW BLK "
     "JNJ PFE MRK ABBV LLY BMY AMGN GILD UNH CVS MDT ABT TMO DHR BIIB "
     "XOM CVX COP SLB OXY HAL EOG "
     "WMT HD LOW TGT COST KO PEP PG MO PM MCD SBUX NKE DIS CMCSA T VZ KHC GIS K KMB CL WBA KR "
     "GE BA CAT DE MMM HON UPS FDX LMT RTX GD NOC EMR F GM "
     "V MA PYPL INTU NOW AMT SPG DOW DD EBAY BKNG EA ATVI").split()
cache = '/tmp/earn_cache.pkl'
E = pickle.load(open(cache,'rb')) if os.path.exists(cache) else {}
for s in U:
    if s in E: continue
    for k in range(3):
        try:
            e = yf.Ticker(s).get_earnings_dates(limit=100); E[s] = e; break
        except Exception as ex:
            time.sleep(2); E[s] = None
pickle.dump(E, open(cache,'wb'))
ok = [s for s in U if E.get(s) is not None and len(E[s]) > 20]
print(f"earnings history for {len(ok)}/{len(U)} tickers")
px = yf.download(ok+['SPY'], start='2003-01-01', auto_adjust=True, progress=False)
O, C = px['Open'], px['Close']; spy = C['SPY']; idx = C.index
rows = []
for s in ok:
    e = E[s].dropna(subset=['Surprise(%)'])
    for ts, r in e.iterrows():
        ts = pd.Timestamp(ts); d = ts.tz_localize(None).normalize() if ts.tzinfo else ts.normalize()
        after = ts.hour >= 12   # after close -> next day reacts
        pos = idx.searchsorted(d, side='right' if after else 'left')
        if pos <= 0 or pos >= len(idx) - 25: continue
        rd = idx[pos]
        o, c, pc = O[s].iloc[pos], C[s].iloc[pos], C[s].iloc[pos-1]
        if not (np.isfinite(o) and np.isfinite(c) and np.isfinite(pc)): continue
        row = dict(sym=s, day=rd, surprise=r['Surprise(%)'], gap=(o/pc-1)*100, held=c > o)
        for H in (5, 10, 20, 40):
            if pos + H < len(idx):
                row[f'x{H}'] = ((C[s].iloc[pos+H]/c - 1) - (spy.iloc[pos+H]/spy.iloc[pos] - 1))*100
        rows.append(row)
D = pd.DataFrame(rows).drop_duplicates(['sym','day'])
D.to_csv('/home/claude/trading-bot/research/mission/pead_events.csv', index=False)
print(f"events: {len(D)}, {D.day.min().date()} .. {D.day.max().date()}\n")
def st(x):
    x = x.dropna(); n = len(x)
    return dict(n=n, mean=round(x.mean(),2), t=round(x.mean()/x.std()*n**.5,2) if n > 2 else None, win=round((x>0).mean()*100))
P = [('2004-2012','2004','2012-12-31'),('2013-2019','2013','2019-12-31'),('2020-2026','2020','2026-12-31')]
for H in (20, 40):
    out = []
    for nm, m in [('ALL events (baseline)', D.index == D.index), ('gap>=3 held', (D.gap>=3)&D.held), ('gap>=3 held surprise>0', (D.gap>=3)&D.held&(D.surprise>0)),
                  ('gap>=5 held surprise>0', (D.gap>=5)&D.held&(D.surprise>0)), ('gap<=-3 not held (short side)', (D.gap<=-3)&~D.held)]:
        for per, a, b in P:
            x = D[m & (D.day >= a) & (D.day <= b)][f'x{H}'] - 0.10   # 0.10% round trip cost
            out.append(dict(rule=nm, period=per, **st(x)))
    print(f"### hold {H} days, excess vs SPY in %, after 0.10% cost\n"); print(pd.DataFrame(out).to_markdown(index=False)); print()
