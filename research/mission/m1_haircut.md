# Multiple-testing haircut of the live sleeves (17 Dec 2026, run J)

Two-sided p from the honest t; Bonferroni over M tests. M=1: idea came from the literature with a fixed rule (counts as one test);
M=25: the families that reached an unseen check; M=150: every family the mission tried. Haircut Sharpe = t_adj / sqrt(years).

| sleeve | t | years | Sharpe (raw) | p | t-hurdle M=25 | p*25 | Sharpe M=25 | p*150 | Sharpe M=150 |
|---|---|---|---|---|---|---|---|---|---|
| mrd (dip-buy, unseen 2005-15) | 2.06 | 10 | 0.64 | 0.0394 | 3.09 | 0.985 | 0.01 | 1.000 | 0.00 |
| rot (alpha next to MRD, unseen 2006-15) | 2.42 | 10 | 0.77 | 0.0155 | 3.09 | 0.388 | 0.27 | 1.000 | 0.00 |
| tme (per-window 2010-26, 3 eras pooled) | 4.10 | 17 | 0.99 | 0.0000 | 3.09 | 0.001 | 0.80 | 0.006 | 0.66 |
| auct (per-window 2010-26, 3 eras pooled) | 2.42 | 17 | 0.59 | 0.0153 | 3.09 | 0.383 | 0.21 | 1.000 | 0.00 |
| pead (point-in-time S&P, 3 periods) | 1.00 | 22 | 0.21 | 0.3151 | 3.09 | 1.000 | 0.00 | 1.000 | 0.00 |

Hurdles: t >= 3.09 (M=25), t >= 3.59 (M=150); HLZ suggest ~3.0 for new factors.

Verdict:
- tme is the only sleeve that clears even M=150 (t ~4.1 pooled) -> strongest, and it has an outside mechanism (index extension).
- auct and rot clear only M=1..~10: both are literature ideas (Lou-Yan-Zhang auction cycle; time-series momentum), so M=1 is fair,
  but treat them as 'probably real, small'.
- mrd (t 2.06 unseen) does NOT survive a haircut if counted as one of 25+ tries; it was picked from 903 variants, so only the
  unseen test counts and that is one test -> keep as 'plausible', which matches M1 (QQQ-like return, half the drawdown).
- pead ~0 after survivorship -> no evidence; matches the 13 Dec 'expect ~0' line.
- Real-money order of proof stays: tme > auct/rot > mrd > pead. Nothing changes on paper; option D (Felix's real account)
  is a risk-management rule (vol sizing), not an alpha claim, so it needs no haircut.
