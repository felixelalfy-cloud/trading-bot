# Bond legs via TMF under the gross cap, 2006-26 (13 Dec 2026)

[variant file m4_tmf_gross.py] Bond-calendar legs via 3x TMF (1/3 the gross for the same exposure) under the 1.9x cap. Base: 1.9x gross cap on the long history 2006-2026 (13 Dec 2026, worker). Reference rules from closes (as m4_replay.py, which
matches the live code 100%): mrd QQQ/SMH/XLK 1/3 each, rot TLT/IAU 0.5 (IAU from 2005), tme VGLT->TLT proxy 0.5, auct SPTL->TLT
proxy -0.5, PEAD from the event files (live 107 all events + wide strong, gap>=5 held surprise>0, max 5, 40 trading days,
10%/5%). Policies: live (held keep size, new entries shrunk in config order), rot+tme+auct 0.35, MRD reserve 1.0, no cap.
Halves 2006-15 / 2016-26. A change needs +0.05 Sharpe in BOTH halves.

| variant                         |   cagr_06-15 |   sharpe_06-15 |   dd_06-15 |   cagr_16-26 |   sharpe_16-26 |   dd_16-26 |
|:--------------------------------|-------------:|---------------:|-----------:|-------------:|---------------:|-----------:|
| no cap                          |         23.9 |           1.1  |      -22.2 |         43.2 |           1.63 |      -23.8 |
| live: cap 1.9 (VGLT/SPTL 1x)    |         21.6 |           1.07 |      -22.3 |         39.8 |           1.62 |      -23.2 |
| tme via TMF (1/3 gross)         |         21.6 |           1.06 |      -22.1 |         41.3 |           1.66 |      -23.1 |
| tme+auct via TMF (1/3 gross)    |         22.7 |           1.09 |      -22.1 |         43.4 |           1.69 |      -22.9 |
| tme+auct via TMF, 0.75 exposure |         25   |           1.15 |      -22.3 |         45   |           1.72 |      -23.4 |

TMF tracking/costs not modelled here (returns = 1x TLT exposure). Uncapped gross: median 1.20x, > 1.9x on 14% of days. Note: rot and tme share the TLT column, so the 0.35 variant scales ROT-TLT/tme together (IAU too).
