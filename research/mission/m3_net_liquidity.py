"""'Fed net liquidity' (WALCL - TGA - ON RRP, FRED weekly/daily) as a timing signal (12 Dec 2026, worker). Popular market lore.
H.4.1 data (Wednesday level) is published Thursday 16:30 ET -> use it from Friday's close. Signal: 1-week and 4-week % change of
net liquidity. Forward: next week's SPY / QQQ return (Fri close -> Fri close). Periods 2009-17 / 2018-26. Also a rule:
hold QQQ only after a positive 4-week change vs buy & hold. Pass = same sign t >= 2 both and rule Sharpe > QQQ in both."""
import numpy as np, pandas as pd, yfinance as yf
rd = lambda s: pd.to_numeric(pd.read_csv(f'/tmp/claude-0/fred_{s}.csv', index_col=0, parse_dates=True).iloc[:, 0], errors='coerce')
w, t, r = rd('WALCL'), rd('WTREGEN'), rd('RRPONTSYD') * 1000
r = r.reindex(w.index, method='ffill').fillna(0)
nl = (w - t.reindex(w.index, method='ffill') - r).dropna()
nl.index = nl.index + pd.Timedelta(days=2)                          # Wednesday level -> usable Friday
px = yf.download(['SPY', 'QQQ'], start='2008-12-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
fri = px.resample('W-FRI').last().dropna()
sig1 = nl.reindex(fri.index, method='ffill').pct_change(1); sig4 = nl.reindex(fri.index, method='ffill').pct_change(4)
rows = []
for s in ['SPY', 'QQQ']:
    f = fri[s].shift(-1) / fri[s] - 1
    for nm, sg in [('1w change', sig1), ('4w change', sig4)]:
        for per, a, b in [('2009-17', '2009', '2017'), ('2018-26', '2018', '2026')]:
            x = pd.DataFrame({'z': sg, 'f': f}).loc[a:b].dropna()
            c = np.corrcoef(x.z, x.f)[0, 1]; tt = c * np.sqrt((len(x) - 2) / (1 - c * c))
            rows.append(dict(sym=s, signal=nm, per=per, weeks=len(x), corr=round(c, 3), t=round(tt, 2), fwd_if_up_bp=round(x[x.z > 0].f.mean() * 1e4, 1), fwd_if_down_bp=round(x[x.z <= 0].f.mean() * 1e4, 1)))
print(pd.DataFrame(rows).to_markdown(index=False))
q = fri['QQQ'].pct_change().shift(-1); on = (sig4 > 0).astype(float); rule = (q * on - on.diff().abs().fillna(0) * 0.0003)
print()
for per, a, b in [('2009-17', '2009', '2017'), ('2018-26', '2018', '2026')]:
    x, y = rule.loc[a:b].dropna(), q.loc[a:b].dropna()
    print(per, f"QQQ only after 4w liquidity rise: Sharpe {x.mean()/x.std()*np.sqrt(52):.2f}, exposure {on.loc[a:b].mean():.2f} | QQQ b&h Sharpe {y.mean()/y.std()*np.sqrt(52):.2f}")
