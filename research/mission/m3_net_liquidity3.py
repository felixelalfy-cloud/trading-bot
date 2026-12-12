"""Robustness of the WALCL/net-liquidity signal (12 Dec 2026, worker): the 4w change is persistent (QE/QT regimes), so weekly
t-stats overstate the evidence. Checks: (1) year-block bootstrap of the mean difference (up-weeks minus down-weeks),
(2) excluding 2020, (3) excluding the big-QE weeks (|4w WALCL change| > 2%), (4) tilt rule SPY 1.5x when 4w net-liq change > 0,
0.5x otherwise (avg ~1x) vs SPY 1x, costs 0.03% per unit traded. Periods 2009-17 / 2018-26."""
import numpy as np, pandas as pd, yfinance as yf
rd = lambda s: pd.to_numeric(pd.read_csv(f'/tmp/claude-0/fred_{s}.csv', index_col=0, parse_dates=True).iloc[:, 0], errors='coerce')
w, t, r = rd('WALCL'), rd('WTREGEN'), rd('RRPONTSYD') * 1000
nl = (w - t.reindex(w.index, method='ffill') - r.reindex(w.index, method='ffill').fillna(0)).dropna(); nl.index += pd.Timedelta(days=2)
wa = w.copy(); wa.index += pd.Timedelta(days=2)
px = yf.download(['SPY'], start='2008-12-01', end='2026-12-12', auto_adjust=True, progress=False)['Close'].squeeze()
fri = px.resample('W-FRI').last().dropna(); f = fri.shift(-1) / fri - 1
s4 = nl.reindex(fri.index, method='ffill').pct_change(4); w4 = wa.reindex(fri.index, method='ffill').pct_change(4)
D = pd.DataFrame({'s': s4, 'w4': w4, 'f': f}).dropna(); D['yr'] = D.index.year
rng = np.random.default_rng(0); out = []
for per, a, b in [('2009-17', 2009, 2017), ('2018-26', 2018, 2026)]:
    for lab, X in [('all', D), ('ex 2020', D[D.yr != 2020]), ('ex big-QE weeks', D[D.w4.abs() <= 0.02])]:
        x = X[(X.yr >= a) & (X.yr <= b)]; yrs = x.yr.unique()
        diff = x[x.s > 0].f.mean() - x[x.s <= 0].f.mean(); bs = []
        for _ in range(2000):
            y = pd.concat([x[x.yr == k] for k in rng.choice(yrs, len(yrs))])
            if (y.s > 0).sum() > 5 and (y.s <= 0).sum() > 5: bs.append(y[y.s > 0].f.mean() - y[y.s <= 0].f.mean())
        bs = np.array(bs)
        out.append(dict(per=per, sample=lab, weeks=len(x), up_share=round((x.s > 0).mean(), 2), diff_bp=round(diff * 1e4, 1), boot_p_le0=round((bs <= 0).mean(), 3)))
print(pd.DataFrame(out).to_markdown(index=False))
wt = np.where(D.s > 0, 1.5, 0.5); wt = pd.Series(wt, index=D.index)
rule = wt * D.f - wt.diff().abs().fillna(0) * 0.0003
print()
for per, a, b in [('2009-17', '2009', '2017'), ('2018-26', '2018', '2026')]:
    x, y = rule.loc[a:b], D.f.loc[a:b]
    print(per, f"tilt 1.5/0.5: Sharpe {x.mean()/x.std()*np.sqrt(52):.2f}, ret {x.mean()*52*100:.1f}%/yr, avg weight {wt.loc[a:b].mean():.2f} | SPY 1x: Sharpe {y.mean()/y.std()*np.sqrt(52):.2f}, ret {y.mean()*52*100:.1f}%/yr")
