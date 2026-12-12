"""(SXRC = IE00BFM6TC58 acc is not on Yahoo; IS04.DE = same index, dist class, auto-adjusted, used as stand-in.) M7 (12 Dec 2026, worker): do option D's other UCITS legs track their US proxies (in EUR)? SXRC.DE vs TLT, 4GLD.DE vs GLD,
XEON.DE (EUR money market) vs 0. Annualized, last 5 years, plus correlation of monthly returns (what the rotation signal uses)."""
import numpy as np, pandas as pd, yfinance as yf
px = yf.download(['IS04.DE','4GLD.DE','XEON.DE','TLT','GLD','EURUSD=X'], start='2021-12-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
fx = px['EURUSD=X']; rows = []
for ucits, us in [('IS04.DE','TLT'), ('4GLD.DE','GLD'), ('XEON.DE', None)]:
    s = px[ucits].dropna()
    if s.empty: rows.append(dict(ucits=ucits, note='no data')); continue
    n = (s.index[-1] - s.index[0]).days / 365.25; e = (s.iloc[-1] / s.iloc[0]) ** (1 / n) - 1
    row = dict(ucits=ucits, from_=str(s.index[0].date()), ucits_pct_yr=round(e * 100, 2))
    if us:
        ref = (px[us] / fx).reindex(s.index).ffill(); q = (ref.iloc[-1] / ref.iloc[0]) ** (1 / n) - 1
        m = pd.concat([s.resample('ME').last().pct_change(), ref.resample('ME').last().pct_change()], axis=1).dropna()
        row.update(us_in_eur_pct_yr=round(q * 100, 2), gap_pct_yr=round((e - q) * 100, 2), monthly_corr=round(m.corr().iloc[0, 1], 3))
    rows.append(row)
print(pd.DataFrame(rows).to_markdown(index=False))
