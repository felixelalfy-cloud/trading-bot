"""When will the PEAD forward test say something? (17 Dec 2026, run I). Counts rule-firing events per year (gap >= 5% held, surprise > 0)
for the live 107 names (pead) and the 239 wide names (peadw, strong only: gap >= 10% or surprise >= 10%), 2022-2026, before the
5-slot cap. Then: months until 30 peadw trades (pre-registered 'drop peadw if flat after ~30 trades'), and how big a mean excess
must be after 30 trades to be distinguishable from 0 (sd of x40 events 2020-26)."""
import os, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__))
out = ['# PEAD forward-test clock (17 Dec 2026, run I)\n', __doc__, '']
for f, name, strong in [('pead_events.csv', 'pead (107)', False), ('pead_events_wide.csv', 'peadw (239, strong only)', True)]:
    d = pd.read_csv(os.path.join(H, f)); d['day'] = pd.to_datetime(d['day'])
    fire = d[(d.gap >= 5) & (d.held == True) & (d.surprise > 0)]
    if strong: fire = fire[(fire.gap >= 10) | (fire.surprise >= 10)]
    rec = fire[fire.day >= '2022-01-01']
    per_yr = rec.groupby(rec.day.dt.year).size()
    rate = per_yr.loc[2022:2025].mean()
    sd = fire[fire.day >= '2020-01-01'].x40.std()
    out.append(f'## {name}\n\nevents per year 2022-26: {per_yr.to_dict()} -> ~{rate:.0f}/yr ({rate / 12:.1f}/month)')
    out.append(f'- months to 30 trades: ~{30 / (rate / 12):.0f}; sd of 40d excess per trade {sd:.1f}% -> after 30 trades the 95% band of the mean is +-{1.96 * sd / np.sqrt(30):.1f} pp')
    out.append(f'- mean x40 2020-26 {fire[fire.day >= "2020-01-01"].x40.mean():+.2f}% (n {len(fire[fire.day >= "2020-01-01"])})\n')
txt = '\n'.join(out); print(txt); open(os.path.join(H, 'm4_pead_review_clock.md'), 'w').write(txt + '\n')
