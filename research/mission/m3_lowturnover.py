"""M3 (12 Dec 2026, mission worker): low-turnover strategies for a small IBKR account.
Monthly rebalance only (fees ~0.10%/side on a ~1,000 EUR account kill daily systems like MRD).
Signal on the last trading day of the month (close), position held from the NEXT day -> no lookahead.
Split: TRAIN 2005-2015 (pick lookback), TEST 2016-2026 (judge). Cost 0.10%/side on turnover.
Variants fixed in advance (no further tuning):
 A  QQQ trend: QQQ if close > SMA(L months) else SHY
 B  Dual momentum top-1 of QQQ/SPY/TLT/GLD by L-month return if > SHY's, else SHY
 C  Top-2 of QQQ/SPY/TLT/GLD/IEF by L-month return, each only if > SHY's (else that half in SHY)
 D  Vol-managed QQQ: weight = min(1, 15% / realized 21d vol) else SHY, monthly
Also: correlation with MRD daily returns (live rule) in the test period.
Note: US-listed ETFs are proxies; an EU retail IBKR account must use UCITS twins (see md)."""
import numpy as np, pandas as pd, yfinance as yf, sys
from tabulate import tabulate

SYMS = ['QQQ', 'SPY', 'TLT', 'GLD', 'IEF', 'SHY', 'SMH', 'XLK']
COST = float(sys.argv[1]) if len(sys.argv) > 1 else 0.001
import os
PK = '/tmp/m3_px.pkl'
if os.path.exists(PK): px = pd.read_pickle(PK)
else:
    px = yf.download(SYMS, start='2003-01-01', end='2026-12-12', auto_adjust=True, progress=False)
    assert px['Close'][SYMS].notna().sum().min() > 4000, px['Close'].notna().sum()
    px.to_pickle(PK)
C = px['Close'].dropna(how='all'); H, L = px['High'], px['Low']
R = C.pct_change()
month_end = C.index.to_series().groupby(C.index.to_period('M')).last()
me = pd.DatetimeIndex(month_end.values)

def run(weights_at_me):
    """weights_at_me: DataFrame indexed by month-end dates, columns symbols. Returns daily net returns."""
    w = weights_at_me.reindex(C.index).ffill().shift(1).fillna(0)   # held from the next day
    gross = (w * R[w.columns]).sum(axis=1)
    turn = w.diff().abs().sum(axis=1).fillna(0)
    return gross - turn * COST, turn

def mom(Lm):
    d = int(Lm * 21)
    return C / C.shift(d) - 1

def var_A(Lm):
    sma = C['QQQ'].rolling(int(Lm * 21)).mean()
    on = (C['QQQ'] > sma).loc[me]
    w = pd.DataFrame(0.0, index=me, columns=['QQQ', 'SHY'])
    w.loc[on, 'QQQ'] = 1; w.loc[~on, 'SHY'] = 1
    return w

def var_B(Lm, uni=('QQQ', 'SPY', 'TLT', 'GLD')):
    m = mom(Lm).loc[me]; w = pd.DataFrame(0.0, index=me, columns=list(uni) + ['SHY'])
    for d in me:
        row = m.loc[d, list(uni)].dropna()
        if row.empty: continue
        b = row.idxmax()
        w.loc[d, b if row[b] > m.loc[d, 'SHY'] else 'SHY'] = 1
    return w

def var_C(Lm, uni=('QQQ', 'SPY', 'TLT', 'GLD', 'IEF')):
    m = mom(Lm).loc[me]; w = pd.DataFrame(0.0, index=me, columns=list(uni) + ['SHY'])
    for d in me:
        row = m.loc[d, list(uni)].dropna().sort_values(ascending=False)
        if len(row) < 2: continue
        for s in row.index[:2]:
            w.loc[d, s if row[s] > m.loc[d, 'SHY'] else 'SHY'] += 0.5
    return w

def var_D(_Lm=None):
    vol = R['QQQ'].rolling(21).std() * np.sqrt(252)
    q = (0.15 / vol).clip(upper=1).loc[me]
    return pd.DataFrame({'QQQ': q, 'SHY': 1 - q})

def stats(r, name, per):
    r = r.loc[per[0]:per[1]].dropna(); n = len(r)
    eq = (1 + r).cumprod(); yrs = n / 252
    return dict(name=name, cagr=round((eq.iloc[-1] ** (1/yrs) - 1) * 100, 1),
                sharpe=round(r.mean() / r.std() * np.sqrt(252), 2),
                maxdd=round((eq / eq.cummax() - 1).min() * 100, 1),
                t=round(r.mean() / r.std() * np.sqrt(n), 2))

TRAIN, TEST = ('2005-01-01', '2015-12-31'), ('2016-01-01', '2026-12-11')
rows, chosen = [], {}
for nm, f, grid in [('A QQQ>SMA', var_A, [6, 10, 12]), ('B dualmom top1', var_B, [3, 6, 12]),
                    ('C top2 abs-mom', var_C, [3, 6, 12]), ('D volmanaged QQQ', var_D, [None])]:
    best = None
    for Lm in grid:
        r, turn = run(f(Lm))
        s = stats(r, f'{nm} L={Lm}', TRAIN)
        if best is None or s['sharpe'] > best[1]['sharpe']: best = (Lm, s, r, turn)
        rows.append(dict(s, period='train'))
    Lm, _, r, turn = best
    chosen[nm] = (Lm, r, turn)

qqq = R['QQQ']; spy = R['SPY']
out = []
for nm, (Lm, r, turn) in chosen.items():
    for per, lab in [(TRAIN, 'TRAIN 2005-15'), (TEST, 'TEST 2016-26')]:
        s = stats(r, f'{nm} L={Lm}', per); s['period'] = lab
        s['trades/yr'] = round((turn.loc[per[0]:per[1]] > 0).sum() / ((pd.Timestamp(per[1]) - pd.Timestamp(per[0])).days / 365.25), 1)
        out.append(s)
for per, lab in [(TRAIN, 'TRAIN 2005-15'), (TEST, 'TEST 2016-26')]:
    out.append(dict(stats(qqq, 'QQQ buy&hold', per), period=lab))
    out.append(dict(stats(spy, 'SPY buy&hold', per), period=lab))

# MRD live rule for correlation (cost 0.03%/side, 1/3 each QQQ/SMH/XLK)
def rsi2(c):
    d = c.diff(); au = d.clip(lower=0).ewm(alpha=.5, adjust=False).mean(); ad = (-d.clip(upper=0)).ewm(alpha=.5, adjust=False).mean()
    return 100 - 100 / (1 + au / ad)
legs = []
for s in ['QQQ', 'SMH', 'XLK']:
    c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]).replace(0, np.nan)
    on = (ibs < 0.3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))
    legs.append((c.pct_change().shift(-1) - 0.0006).where(on, 0.0))
mrd = pd.concat(legs, axis=1).mean(axis=1).shift(1)

yr = {}
for nm, (Lm, r, _) in chosen.items():
    yr[nm] = r.groupby(r.index.year).apply(lambda x: (1 + x).prod() - 1) * 100
yr['QQQ B&H'] = qqq.groupby(qqq.index.year).apply(lambda x: (1 + x).prod() - 1) * 100
Y = pd.DataFrame(yr).loc[2005:].round(1)

corr = {nm: round(r.loc[TEST[0]:TEST[1]].corr(mrd.loc[TEST[0]:TEST[1]]), 2) for nm, (_, r, _) in chosen.items()}
corr['QQQ B&H'] = round(qqq.loc[TEST[0]:].corr(mrd.loc[TEST[0]:]), 2)

# 50/50 combo: best test candidate + MRD (daily rebalanced, for information)
md = [f'# M3 low-turnover test (cost {COST*100:.2f}%/side, monthly)\n',
      'Lookback picked on TRAIN by Sharpe, then frozen for TEST.\n',
      tabulate(out, headers='keys', tablefmt='pipe'), '\n\n## All train grid\n', tabulate(rows, headers='keys', tablefmt='pipe'),
      '\n\n## Per year %\n', Y.T.to_markdown(), '\n\n## Correlation with MRD daily returns (test 2016-26)\n', str(corr)]
for nm, (Lm, r, _) in chosen.items():
    combo = 0.5 * r + 0.5 * mrd
    for per, lab in [(TRAIN, 'TRAIN'), (TEST, 'TEST')]:
        md.append(f"\n50/50 {nm} + MRD {lab}: {stats(combo, '', per)}")
open(f'm3_lowturnover_cost{int(COST*1e4)}bp.md', 'w').write('\n'.join(md) + '\n')
print('\n'.join(md))
