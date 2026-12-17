"""17 Dec 2026 (worker, run N): closed-end fund discount mean reversion (NEW data: Yahoo NAV tickers X<sym>X).
Universe: 76 US-listed CEFs with daily NAV on Yahoo since ~2005 (equity, muni, credit, utility, option-income; list from probe;
survivors only = bias, see md). Discount D = close / NAV - 1 (both unadjusted). Signal z = (D - mean252(D)) / std252(D), computed
with data up to day t-1 (NAV is published after the close), traded at the close of day t. Pre-registered:
 M: month-end rebalance, long the 20% with the LOWEST z (cheapest vs own history), equal weight, 1 month.
 W: same, weekly (Friday) rebalance.
Benchmark EW = all CEFs equal weight (the CEF beta). Edge = cheap - EW (daily). Cost 0.10%/side on turnover (CEF spreads).
Pass = cheap-minus-EW Sharpe >= 0.8 and t >= 2 in BOTH 2006-15 and 2016-26 after costs; then check long-only vs QQQ."""
import json, os, numpy as np, pandas as pd, yfinance as yf
from lib import stats, alpha
HERE = os.path.dirname(os.path.abspath(__file__))
OK = {'GAM': 'XGAMX', 'USA': 'XUSAX', 'GDV': 'XGDVX', 'BME': 'XBMEX', 'BST': 'XBSTX', 'EOS': 'XEOSX', 'ETY': 'XETYX', 'ETV': 'XETVX', 'EXG': 'XEXGX',
      'UTF': 'XUTFX', 'UTG': 'XUTGX', 'RVT': 'XRVTX', 'NIE': 'XNIEX', 'BDJ': 'XBDJX', 'BOE': 'XBOEX', 'CII': 'XCIIX', 'EOI': 'XEOIX', 'ETW': 'XETWX',
      'GOF': 'XGOFX', 'PDI': 'XPDIX', 'PTY': 'XPTYX', 'PCN': 'XPCNX', 'NAD': 'XNADX', 'NEA': 'XNEAX', 'NVG': 'XNVGX', 'NZF': 'XNZFX', 'MUA': 'XMUAX',
      'MHD': 'XMHDX', 'JPC': 'XJPCX', 'JQC': 'XJQCX', 'HYT': 'XHYTX', 'BTZ': 'XBTZX', 'EVV': 'XEVVX', 'EFR': 'XEFRX', 'EVT': 'XEVTX', 'BGY': 'XBGYX',
      'BGR': 'XBGRX', 'CSQ': 'XCSQX', 'RQI': 'XRQIX', 'RNP': 'XRNPX', 'FFC': 'XFFCX', 'HQH': 'XHQHX', 'HQL': 'XHQLX', 'THQ': 'XTHQX', 'GGN': 'XGGNX',
      'GLU': 'XGLUX', 'GUT': 'XGUTX', 'NFJ': 'XNFJX', 'NCV': 'XNCVX', 'NCZ': 'XNCZX', 'DNP': 'XDNPX', 'DPG': 'XDPGX', 'BUI': 'XBUIX', 'JCE': 'XJCEX',
      'JRS': 'XJRSX', 'IGR': 'XIGRX', 'AWF': 'XAWFX', 'EAD': 'XEADX', 'NML': 'XNMLX', 'TYG': 'XTYGX', 'DSL': 'XDSLX', 'EMD': 'XEMDX', 'MIN': 'XMINX',
      'PPT': 'XPPTX', 'PIM': 'XPIMX', 'MMT': 'XMMTX', 'JHS': 'XJHSX', 'HTD': 'XHTDX', 'FPF': 'XFPFX', 'PFD': 'XPFDX', 'PFO': 'XPFOX', 'DFP': 'XDFPX',
      'FOF': 'XFOFX', 'IFN': 'XIFNX', 'SWZ': 'XSWZX', 'IIF': 'XIIFX'}
CACHE = '/tmp/claude-0/cef/px.pkl'
if os.path.exists(CACHE): raw = pd.read_pickle(CACHE)
else:
    raw = yf.download(list(OK) + list(OK.values()) + ['QQQ', 'SPY'], start='2004-01-01', end='2026-12-17', auto_adjust=False, progress=False)
    raw.to_pickle(CACHE)
P, A, N = raw['Close'][list(OK)], raw['Adj Close'][list(OK)], raw['Close'][list(OK.values())]
N.columns = list(OK)
N = N.where(N > 0)
# stale NAV guard: NAV unchanged for 3+ days -> treat as missing
N = N.where(N.diff().ne(0) | N.diff().isna()).ffill(limit=2)
D = P / N - 1
D = D.where(D.abs() < 0.6)
z = ((D - D.rolling(252, min_periods=200).mean()) / D.rolling(252, min_periods=200).std()).shift(1)
R = A.pct_change().where(A.pct_change().abs() < 0.5)
q = raw['Adj Close']['QQQ'].pct_change()


def run(freq):
    idx = R.index
    if freq == 'M': reb = pd.Series(idx, index=idx).groupby(idx.to_period('M')).last().values
    else: reb = pd.Series(idx, index=idx).groupby(idx.to_period('W-FRI')).last().values
    reb = set(pd.to_datetime(reb))
    w = pd.DataFrame(0.0, index=idx, columns=R.columns); cur = pd.Series(0.0, index=R.columns)
    ew = pd.DataFrame(0.0, index=idx, columns=R.columns); cure = cur.copy()
    for d in idx:
        if d in reb:
            zz = z.loc[d].dropna(); zz = zz[R.loc[:d].iloc[-1:].columns.intersection(zz.index)]
            if len(zz) >= 20:
                k = max(1, int(len(zz) * 0.2)); pick = zz.nsmallest(k).index
                cur = pd.Series(0.0, index=R.columns); cur[pick] = 1.0 / k
                cure = pd.Series(0.0, index=R.columns); cure[zz.index] = 1.0 / len(zz)
        w.loc[d] = cur; ew.loc[d] = cure
    wl, el = w.shift(1).fillna(0), ew.shift(1).fillna(0)  # weights set at close d earn from d+1
    gross = (wl * R.fillna(0)).sum(1); egross = (el * R.fillna(0)).sum(1)
    turn = w.diff().abs().sum(1).fillna(0); eturn = ew.diff().abs().sum(1).fillna(0)
    return gross - 0.001 * turn, egross - 0.001 * eturn, turn


rows, extra = [], []
for f in ['M', 'W']:
    cheap, ew, turn = run(f)
    for per, a, b in [('2006-15', '2006', '2015'), ('2016-26', '2016', '2026'), ('all', '2006', '2026')]:
        e, c, x = stats((cheap - ew).loc[a:b]), stats(cheap.loc[a:b]), stats(ew.loc[a:b])
        al = alpha(cheap.loc[a:b], q.loc[a:b])
        rows.append(dict(freq=f, period=per, edge_cagr=e['cagr'], edge_sharpe=e['sharpe'], edge_t=e['t'], edge_dd=e['maxdd'], cheap_cagr=c['cagr'],
                         cheap_sharpe=c['sharpe'], cheap_dd=c['maxdd'], ew_cagr=x['cagr'], ew_sharpe=x['sharpe'], alpha_qqq=al['alpha_yr'],
                         alpha_t=al['alpha_t'], beta=al['beta'], turn_yr=round(turn.loc[a:b].sum() / ((pd.Timestamp(b + '-12-31') - pd.Timestamp(a)).days / 365), 1)))
    yr = (cheap - ew).groupby(cheap.index.year).sum() * 100
    extra.append(f'{f} edge per year %: ' + ', '.join(f'{y}:{v:.1f}' for y, v in yr.loc[2006:].items()))
T = pd.DataFrame(rows)
print(T.to_string()); print('\n'.join(extra))
open(os.path.join(HERE, 'm3_cef_discount.md'), 'w').write('# CEF discount mean reversion (17 Dec 2026, run N)\n\n' + __doc__ + '\n\n' + T.to_markdown(index=False) + '\n\n' + '\n\n'.join(extra) + '\n')
