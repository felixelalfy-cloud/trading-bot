# Foreign official custody holdings (H.4.1) -> TLT

Treasuries' (FRED WMTSECL1, weekly Wednesday level, from Jul 2007; published Thursday 16:30 ET) -> long Treasuries (TLT).
Idea (closed N22 as 'id unknown'): foreign central banks selling/buying Treasuries = supply/demand pressure on long bonds.
Signal: 4-week % change of holdings, known at the Thursday close + 1 day -> trade the Friday close (lag safe). Test:
(a) next-4-week TLT excess return (vs SHY) by signal sign / tercile; (b) switch: hold TLT only when 4w change > 0 (else SHY),
weekly, 0.03%/side, vs TLT buy & hold. Periods 2008-16 / 2017-26 fixed in advance.

## 2008-2016
- weeks: 470, share signal > 0: 68%
- next-4w TLT-SHY: signal>0 +0.39% vs <=0 +0.54%
- next-week TLT-SHY diff: -8.4 bp/wk, t -0.43; terciles low/mid/high bp/wk: low +17.1, mid +23.1, high -6.9
- switch TLT/SHY Sharpe 0.31 (CAGR 3.2%) vs TLT b&h 0.48

## 2017-2026
- weeks: 520, share signal > 0: 45%
- next-4w TLT-SHY: signal>0 -0.19% vs <=0 -0.12%
- next-week TLT-SHY diff: +0.8 bp/wk, t +0.05; terciles low/mid/high bp/wk: low -0.0, mid -2.8, high -8.0
- switch TLT/SHY Sharpe 0.04 (CAGR 0.0%) vs TLT b&h -0.01

