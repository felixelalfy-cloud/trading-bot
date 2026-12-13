"""M4 drawdown band vs today's high volatility (13 Dec 2026, worker). The mid-March 2027 rule stops/reviews the paper core
(MRD + ROT, core_shadow) if its drawdown breaks a band set from an unseen-period bootstrap: 3 months -12.5%. Now QQQ 21-day vol
is ~41-48%. Question: how often did the core break -12.5% within 3 months when it STARTED in a high-vol state (QQQ 21d vol
> 35%), vs all starts? If the false-alarm rate is high in high vol, the band must be read with that in mind (rule unchanged)."""
import numpy as np, pandas as pd, yfinance as yf, sys
sys.path.insert(0, '../../tools')
import core_shadow as cs
raw = yf.download(cs.MRD + cs.ROT, start='1999-06-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L = raw['Close'], raw['High'], raw['Low']
r, w = cs.run(C, H, L, start='2001-01-02')
q = C['QQQ'].pct_change(); vol = q.rolling(21).std() * np.sqrt(252)
eq = (1 + r).cumprod(); idx = r.index; rows = []
starts = idx[::5]
res = []
for s in starts:
    i = idx.get_loc(s); j = min(i + 63, len(idx) - 1)
    if j - i < 60: continue
    e = eq.iloc[i:j + 1] / eq.iloc[i]; dd = (e / e.cummax() - 1).min()
    res.append(dict(start=s, vol=vol.loc[s], dd=dd, ret=e.iloc[-1] - 1))
R = pd.DataFrame(res).dropna()
for nm, m in [('all starts', R.vol > 0), ('QQQ vol > 35%', R.vol > 0.35), ('QQQ vol 25-35%', (R.vol > 0.25) & (R.vol <= 0.35)), ('QQQ vol < 25%', R.vol <= 0.25)]:
    x = R[m]; rows.append(dict(group=nm, n_starts=len(x), p_dd_below_12_5=round((x.dd < -0.125).mean() * 100, 1), median_dd=round(x.dd.median() * 100, 1),
                              p10_dd=round(x.dd.quantile(0.1) * 100, 1), median_3m_ret=round(x.ret.median() * 100, 1)))
o = pd.DataFrame(rows).to_markdown(index=False); print(o)
open('m4_band_highvol.md', 'w').write('# M4 band false-alarm rate in high volatility (13 Dec 2026)\n\n' + __doc__ + '\n\n2001-2026, starts every 5 days, 63-day horizon:\n\n' + o + '\n')
# 13 Dec 2026 add-on: core day-to-day risk and MRD edge by volatility state (decided at the previous close)
v = vol.shift(1).reindex(idx); rows2 = []
mrd_r = (w[cs.MRD].shift(1) * C[cs.MRD].pct_change()).sum(axis=1).reindex(idx)
for nm, m in [('QQQ vol > 35%', v > 0.35), ('25-35%', (v > 0.25) & (v <= 0.35)), ('< 25%', v <= 0.25)]:
    x = r[m]; y = mrd_r[m]
    rows2.append(dict(state=nm, days=int(m.sum()), core_daily_sd_pct=round(x.std() * 100, 2), core_worst_day_pct=round(x.min() * 100, 1),
                      core_sharpe=round(x.mean() / x.std() * np.sqrt(252), 2), mrd_sharpe=round(y.mean() / y.std() * np.sqrt(252), 2)))
o2 = pd.DataFrame(rows2).to_markdown(index=False); print(o2)
open('m4_band_highvol.md', 'a').write('\nCore day-to-day risk and edge by volatility state (2001-26):\n\n' + o2 + '\n')
