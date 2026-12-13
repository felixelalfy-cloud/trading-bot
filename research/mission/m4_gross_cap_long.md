# 1.9x gross cap, 2006-26 (13 Dec 2026)

1.9x gross cap on the long history 2006-2026 (13 Dec 2026, worker). Reference rules from closes (as m4_replay.py, which
matches the live code 100%): mrd QQQ/SMH/XLK 1/3 each, rot TLT/IAU 0.5 (IAU from 2005), tme VGLT->TLT proxy 0.5, auct SPTL->TLT
proxy -0.5, PEAD from the event files (live 107 all events + wide strong, gap>=5 held surprise>0, max 5, 40 trading days,
10%/5%). Policies: live (held keep size, new entries shrunk in config order), rot+tme+auct 0.35, MRD reserve 1.0, no cap.
Halves 2006-15 / 2016-26. A change needs +0.05 Sharpe in BOTH halves.

| variant                    |   cagr_06-15 |   sharpe_06-15 |   dd_06-15 |   cagr_16-26 |   sharpe_16-26 |   dd_16-26 |
|:---------------------------|-------------:|---------------:|-----------:|-------------:|---------------:|-----------:|
| no cap                     |         24   |           1.11 |      -22.2 |         43.2 |           1.63 |      -23.8 |
| live: cap 1.9              |         21   |           1.04 |      -22.3 |         40.2 |           1.63 |      -22.9 |
| cap 1.9, rot+tme+auct 0.35 |         20.5 |           1.01 |      -20.2 |         40   |           1.6  |      -22.9 |
| cap 1.9 + MRD reserve 1.0  |         18.5 |           0.93 |      -20.4 |         40   |           1.61 |      -22.9 |
| cap 1.9 + MRD reserve 0.67 |         21   |           1.04 |      -22   |         41.2 |           1.66 |      -22.9 |
| cap 1.9, pead 7/3.5%       |         21.2 |           1.13 |      -20.6 |         37.6 |           1.6  |      -22.2 |

Uncapped gross: median 1.20x, > 1.9x on 14% of days. Note: rot and tme share the TLT column, so the 0.35 variant scales ROT-TLT/tme together (IAU too).
