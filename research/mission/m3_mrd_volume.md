# MRD with volume filters (rule fixed in advance; 12 Dec 2026, worker)

| variant   |   sh 00-04 |   cagr 00-04 |   dd 00-04 |   sh 05-15 |   cagr 05-15 |   dd 05-15 |   sh 16-26 |   cagr 16-26 |   dd 16-26 |
|:----------|-----------:|-------------:|-----------:|-----------:|-------------:|-----------:|-----------:|-------------:|-----------:|
| live      |       0.41 |          7.3 |      -35.7 |       0.65 |          7.6 |      -15.8 |       1.36 |         23.3 |      -19.3 |
| high      |       1.04 |         16.7 |      -15.5 |       0.41 |          3.1 |      -12.5 |       1.02 |         12.5 |      -12.9 |
| low       |      -0.51 |         -8.3 |      -57.3 |       0.49 |          3.8 |      -15.5 |       1    |          9.1 |      -10.4 |
| size      |       0.81 |         20   |      -24.6 |       0.55 |          6.7 |      -18.8 |       1.2  |         24.3 |      -20.9 |
## Verdict: FAIL (rule fixed in advance)
- High-volume-only / volume sizing are worse in 2005-15 (0.41 / 0.55 vs 0.65) and 2016-26 (1.02 / 1.20 vs 1.36). Only 2000-04 improves (high-vol 1.04 vs 0.41, DD -16% vs -36%): a crash-only effect, not a rule. Keep live.
