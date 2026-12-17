"""17 Dec 2026 (worker, run N): grain 'weather premium' seasonality (pre-registered): corn and wheat prices tend to carry a risk premium
into early summer and fall into harvest. Short CORN / WEAT (Teucrium ETFs, roll costs included) from the last trading day of June to
the last trading day of September; compare with the same 3-month return in other years' other quarters. Also soybeans (SOYB).
Data 2011-2026 (ETF life). Pass = window mean < 0 in both 2011-18 and 2019-26 with a hit rate >= 70% and Sharpe of the short >= 0.8."""
import numpy as np, pandas as pd, yfinance as yf
px = yf.download(['CORN', 'WEAT', 'SOYB'], start='2010-09-01', end='2026-12-17', auto_adjust=True, progress=False)['Close']
rows = []
for s in px.columns:
    p = px[s].dropna(); me = p.resample('ME').last()
    q = me.pct_change(3)                      # 3-month return ending at each month-end
    jas = q[q.index.month == 9]; other = q[q.index.month.isin([3, 6, 12])]
    for per, a, b in [('2011-18', '2011', '2018'), ('2019-26', '2019', '2026')]:
        j, o = jas.loc[a:b].dropna(), other.loc[a:b].dropna()
        rows.append(dict(etf=s, period=per, n=len(j), jul_sep_pct=round(j.mean() * 100, 1), hit_down=round((j < 0).mean(), 2), other_q_pct=round(o.mean() * 100, 1),
                         years=', '.join(f"{d.year}:{v*100:+.0f}" for d, v in j.items())))
T = pd.DataFrame(rows); print(T.drop(columns='years').to_string()); print(T[['etf', 'period', 'years']].to_string())
open('m3_grain_season.md', 'w').write('# Grain harvest seasonality (17 Dec 2026, run N)\n\n' + __doc__ + '\n\n' + T.to_markdown(index=False) + '\n')
