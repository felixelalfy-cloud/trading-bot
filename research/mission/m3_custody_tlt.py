"""17 Dec 2026 (worker, run O): NEW DATA - Fed H.4.1 'securities held in custody for foreign official accounts: marketable
Treasuries' (FRED WMTSECL1, weekly Wednesday level, from Jul 2007; published Thursday 16:30 ET) -> long Treasuries (TLT).
Idea (closed N22 as 'id unknown'): foreign central banks selling/buying Treasuries = supply/demand pressure on long bonds.
Signal: 4-week % change of holdings, known at the Thursday close + 1 day -> trade the Friday close (lag safe). Test:
(a) next-4-week TLT excess return (vs SHY) by signal sign / tercile; (b) switch: hold TLT only when 4w change > 0 (else SHY),
weekly, 0.03%/side, vs TLT buy & hold. Periods 2008-16 / 2017-26 fixed in advance."""
import numpy as np, pandas as pd, yfinance as yf, os
H = os.path.dirname(os.path.abspath(__file__))
f = pd.read_csv(os.path.join(H, 'fred_WMTSECL1.csv'), parse_dates=['observation_date']).set_index('observation_date')['WMTSECL1']
f = f[f > 0].astype(float)
px = yf.download(['TLT', 'SHY'], start='2007-06-01', end='2026-12-17', auto_adjust=True, progress=False)['Close']
fri = px.resample('W-FRI').last().dropna()
sig = f.pct_change(4)
sig.index = sig.index + pd.Timedelta(days=2)              # Wed level -> usable at the Friday close
sig = sig.reindex(fri.index, method='ffill', limit=1)
r = fri.pct_change().shift(-1)                              # next week's return, decided at this Friday close
ex = r['TLT'] - r['SHY']
fwd4 = (fri['TLT'].shift(-4) / fri['TLT'] - 1) - (fri['SHY'].shift(-4) / fri['SHY'] - 1)
out = ['# Foreign official custody holdings (H.4.1) -> TLT\n', __doc__.split('\n', 1)[1], '']
def st(x):
    x = x.dropna(); return x.mean() / x.std() * np.sqrt(52) if len(x) > 20 and x.std() > 0 else np.nan
for a, b in [('2008', '2016'), ('2017', '2026')]:
    s, e4, e1 = sig[a:b], fwd4[a:b], ex[a:b]
    up, dn = e4[s > 0], e4[s <= 0]
    # non-overlapping t on weekly next-week returns
    d1 = e1[s > 0].mean() - e1[s <= 0].mean()
    se = np.sqrt(e1[s > 0].var() / max(1, (s > 0).sum()) + e1[s <= 0].var() / max(1, (s <= 0).sum()))
    q = pd.qcut(s.rank(method='first'), 3, labels=['low', 'mid', 'high'])
    terc = e1.groupby(q).mean() * 1e4
    on = (s > 0).astype(float)
    sw = (on * r['TLT'] + (1 - on) * r['SHY'] - on.diff().abs().fillna(0) * 0.0003 * 2)[a:b]
    bh = r['TLT'][a:b]
    out.append(f"## {a}-{b}\n- weeks: {s.notna().sum()}, share signal > 0: {(s > 0).mean():.0%}")
    out.append(f"- next-4w TLT-SHY: signal>0 {up.mean()*100:+.2f}% vs <=0 {dn.mean()*100:+.2f}%")
    out.append(f"- next-week TLT-SHY diff: {d1*1e4:+.1f} bp/wk, t {d1/se:+.2f}; terciles low/mid/high bp/wk: "
               + ', '.join(f'{k} {v:+.1f}' for k, v in terc.items()))
    out.append(f"- switch TLT/SHY Sharpe {st(sw):.2f} (CAGR {((1+sw.dropna()).prod()**(52/sw.notna().sum())-1)*100:.1f}%) vs TLT b&h {st(bh):.2f}\n")
txt = '\n'.join(out); print(txt); open(os.path.join(H, 'm3_custody_tlt.md'), 'w').write(txt + '\n')
