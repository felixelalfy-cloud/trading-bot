"""17 Dec 2026 (worker, run N): how often do Yahoo (engine source) and Nasdaq (earn_fetch.py) agree on the EPS surprise for the live
PEAD names? Yahoo: yfinance get_earnings_dates(limit=40) per name (~10 years). Nasdaq: /tmp/claude-0/earn history. Match on date
(+-1 day). Report: sign agreement, 'strong' (>= 10%) agreement, and how many live-rule decisions (surprise > 0) would flip."""
import os, json, glob, re, warnings, numpy as np, pandas as pd, yfinance as yf
from concurrent.futures import ThreadPoolExecutor
warnings.filterwarnings('ignore')
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(H))
cfg = json.load(open(os.path.join(ROOT, 'research/brute/live_tomorrow.json')))
syms = sorted({s for st in cfg['strategies'] if st['id'] == 'pead' for s in st['symbols']})
def one(s):
    try:
        e = yf.Ticker(s).get_earnings_dates(limit=40)
        if e is None: return []
        return [(s, pd.Timestamp(ts).tz_localize(None).normalize() if pd.Timestamp(ts).tzinfo is None else pd.Timestamp(ts).tz_convert('America/New_York').tz_localize(None).normalize(),
                 r.get('Surprise(%)'), r.get('Reported EPS'), r.get('EPS Estimate')) for ts, r in e.iterrows()]
    except Exception: return []
with ThreadPoolExecutor(6) as ex: Y = pd.DataFrame([x for rs in ex.map(one, syms) for x in rs], columns=['sym', 'd', 'y_sp', 'y_eps', 'y_est']).dropna(subset=['y_sp'])
N = pd.concat([pd.read_csv(f) for f in sorted(glob.glob('/tmp/claude-0/earn/*.csv'))])
N = N[N.sym.isin(syms)].copy(); N['d'] = pd.to_datetime(N.date); N['n_sp'] = pd.to_numeric(N.sp, errors='coerce')
N = N.dropna(subset=['n_sp'])
m = []
for r in Y.itertuples():
    c = N[(N.sym == r.sym) & ((N.d - r.d).abs() <= pd.Timedelta(days=1))]
    if len(c): m.append(dict(sym=r.sym, d=r.d, y=float(r.y_sp), n=float(c.n_sp.iloc[0]), y_eps=r.y_eps, n_eps=c.eps.iloc[0]))
M = pd.DataFrame(m)
res = dict(yahoo_rows=len(Y), matched=len(M), years=f"{M.d.min():%Y}-{M.d.max():%Y}" if len(M) else '-',
           sign_agree=round(((M.y > 0) == (M.n > 0)).mean(), 3), strong_agree=round(((M.y >= 10) == (M.n >= 10)).mean(), 3),
           beat_flip_share=round(((M.y > 0) != (M.n > 0)).mean(), 3), corr=round(M[['y', 'n']].corr().iloc[0, 1], 2),
           median_abs_diff_pp=round((M.y - M.n).abs().median(), 2))
print(res)
bad = M[(M.y > 0) != (M.n > 0)].sort_values('d').tail(15)
print(bad.to_string())
open(os.path.join(H, 'pead_source_agree.md'), 'w').write('# PEAD: Yahoo vs Nasdaq EPS surprise agreement (17 Dec 2026, run N)\n\n' + __doc__ + '\n\n' + pd.DataFrame([res]).to_markdown(index=False)
    + '\n\nLatest sign disagreements:\n\n' + bad.to_markdown(index=False) + '\n')
