"""12 Dec 2026 (worker): PEAD rule on ~200 UNSEEN US stocks (not in the 107 the rule was built on).
Same rule as live: reaction-day gap>=5%, held (close>open), EPS surprise>0, entry reaction-day close, hold 40d,
excess vs SPY, 0.10% round trip. Also gap>=3 variant and all-event baseline. Quarter-clustered t."""
import os, sys, time, pickle, pandas as pd, numpy as np, yfinance as yf
import json
OLD = set(json.load(open(os.path.join(os.path.dirname(__file__), '../brute/live_tomorrow.json')))['strategies'][2]['symbols'])
U2 = ("ACN ADI ADP ADSK AEP AFL A APD APH ADM AJG ALL AMP ANET AON APA APTD AZO BAX BBY BDX BK BKR BR BSX BX CARR CB CCI CDNS CEG CHTR CI CINF CLX CME CMG CMI CNC "
      "COO CPB CPRT CSX CTAS CTSH D DAL DG DGX DLR DLTR DPZ DRI DTE DUK DVN DXCM EA ECL ED EFX EIX EL ELV EQIX ES ETN ETR EW EXC EXPE FANG FAST FCX FIS FITB FTNT "
      "GLW GPN GRMN GWW HCA HES HIG HLT HPQ HRL HSY HUM ICE IDXX ILMN INCY IP IPG IR ISRG IT ITW JCI K KDP KEY KMI KMX LEN LH LHX LULU LUV LVS LYB MAR MAS MCHP MCK "
      "MCO MDLZ MGM MHK MKC MLM MMC MNST MOS MPC MRNA MSCI MSI MTB MTD NEE NEM NI NSC NTAP NTRS NUE NVR NWL O ODFL OKE OMC ON ORLY OTIS PANW PAYX PCAR PCG PEG PGR PH PHM PKG "
      "PLD PPG PPL PSA PSX PWR QRVO RCL REGN RF RL RMD ROK ROP ROST RSG SBAC SHW SJM SNPS SO SPGI SRE STT STX STZ SWK SWKS SYF SYK SYY TAP TDG TEL TER TFC TJX TMUS "
      "TROW TRV TSCO TSN TT TTWO TYL UAL ULTA UNP URI VFC VLO VMC VRSK VRSN VRTX VTR WAB WAT WBD WDC WEC WELL WHR WM WMB WY WYNN XEL XYL YUM ZBH ZBRA ZTS "
      "CRWD DDOG SNOW ZS TEAM WDAY SQ SHOP UBER ABNB ROKU ETSY TWLO DOCU OKTA MDB NET PINS SNAP LYFT HOOD").split()
U2 = [s for s in dict.fromkeys(U2) if s not in OLD]
cache = '/tmp/claude-0/earn_cache_wide.pkl'; os.makedirs('/tmp/claude-0', exist_ok=True)
E = pickle.load(open(cache, 'rb')) if os.path.exists(cache) else {}
t0 = time.time()
for i, s in enumerate(U2):
    if s in E: continue
    for k in range(3):
        try: E[s] = yf.Ticker(s).get_earnings_dates(limit=100); break
        except Exception: time.sleep(2); E[s] = None
    if i % 25 == 0: pickle.dump(E, open(cache, 'wb')); print(i, s, round(time.time()-t0), flush=True)
pickle.dump(E, open(cache, 'wb'))
ok = [s for s in U2 if E.get(s) is not None and len(E[s]) > 8]
print(f"earnings history for {len(ok)}/{len(U2)} unseen tickers", flush=True)
px = yf.download(ok + ['SPY'], start='2003-01-01', auto_adjust=True, progress=False)
O, C = px['Open'], px['Close']; spy = C['SPY']; idx = C.index
rows = []
for s in ok:
    e = E[s].dropna(subset=['Surprise(%)'])
    for ts, r in e.iterrows():
        ts = pd.Timestamp(ts); d = ts.tz_localize(None).normalize() if ts.tzinfo else ts.normalize()
        pos = idx.searchsorted(d, side='right' if ts.hour >= 12 else 'left')
        if pos <= 0 or pos >= len(idx) - 2: continue
        o, c, pc = O[s].iloc[pos], C[s].iloc[pos], C[s].iloc[pos-1]
        if not (np.isfinite(o) and np.isfinite(c) and np.isfinite(pc)): continue
        row = dict(sym=s, day=idx[pos], surprise=r['Surprise(%)'], gap=(o/pc-1)*100, held=c > o)
        for H in (20, 40):
            if pos + H < len(idx): row[f'x{H}'] = ((C[s].iloc[pos+H]/c-1) - (spy.iloc[pos+H]/spy.iloc[pos]-1))*100
        rows.append(row)
D = pd.DataFrame(rows).drop_duplicates(['sym', 'day']); D['day'] = pd.to_datetime(D['day'])
D.to_csv(os.path.join(os.path.dirname(__file__), 'pead_events_wide.csv'), index=False)
P = [('2004-2012', '2004', '2012-12-31'), ('2013-2019', '2013', '2019-12-31'), ('2020-2026', '2020', '2026-12-31'), ('ALL', '2004', '2026-12-31')]
def st(x):
    x = x.dropna(); n = len(x)
    return dict(n=n, mean=round(x.mean(), 2) if n else None, t=round(x.mean()/x.std()*n**.5, 2) if n > 2 else None, win=round((x > 0).mean()*100) if n else None)
out = [f"# PEAD on {len(ok)} UNSEEN stocks ({len(D)} events, {D.day.min().date()}..{D.day.max().date()})\n",
       "Excess vs SPY per trade in %, after 0.10% round trip. Rule fixed in advance (same as the live paper rule).\n"]
rules = [('ALL events (baseline)', D.index == D.index), ('gap>=3 held surprise>0', (D.gap >= 3) & D.held & (D.surprise > 0)),
         ('LIVE: gap>=5 held surprise>0', (D.gap >= 5) & D.held & (D.surprise > 0)), ('gap>=5 held, any surprise', (D.gap >= 5) & D.held)]
for H in (20, 40):
    tab = []
    for nm, m in rules:
        for per, a, b in P:
            tab.append(dict(rule=nm, period=per, **st(D[m & (D.day >= a) & (D.day <= b)][f'x{H}'] - 0.10)))
    out.append(f"## hold {H}d\n\n" + pd.DataFrame(tab).to_markdown(index=False) + "\n")
# quarter-clustered: per quarter mean(rule) - mean(all), t over quarters
m = (D.gap >= 5) & D.held & (D.surprise > 0)
D['q'] = D.day.dt.to_period('Q')
base = D.groupby('q')['x40'].mean(); rq = D[m].groupby('q')['x40'].mean()
edge = (rq - base.reindex(rq.index)).dropna()
tab = []
for per, a, b in P:
    e = edge[(edge.index.start_time >= a) & (edge.index.start_time <= b)]
    tab.append(dict(period=per, quarters=len(e), mean_edge=round(e.mean(), 2), t=round(e.mean()/e.std()*len(e)**.5, 2) if len(e) > 2 else None, pos=f"{(e > 0).mean()*100:.0f}%"))
out.append("## LIVE rule, quarter-clustered edge vs all-event baseline, 40d\n\n" + pd.DataFrame(tab).to_markdown(index=False) + "\n")
# events per year (trade count for the engine)
out.append(f"LIVE-rule events per year (unseen set): {m.groupby(D.day.dt.year).sum().tail(8).to_dict()}\n")
open(os.path.join(os.path.dirname(__file__), 'pead_wide.md'), 'w').write("\n".join(out)); print("\n".join(out))
