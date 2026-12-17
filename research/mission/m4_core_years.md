# Engine core per year incl. 2026 YTD (17 Dec 2026, run N)

17 Dec 2026 (worker, run N): per-year table of the engine CORE (MRD + 0.5 ROT + 0.5 tme + 0.5 auct; PEAD left out = honest base)
from tools/core_shadow.py with prices to 16 Dec 2026, vs QQQ buy & hold, cost 0.03%/side. Shows what the paper engine would have made
each year incl. 2026 YTD (the engine itself was off most of Dec).

|   Date |   engine_core_% |   QQQ_% |   engine_maxDD_% |
|-------:|----------------:|--------:|-----------------:|
|   2005 |             2.9 |    10.3 |             -8   |
|   2006 |            17.6 |     7.1 |            -16.5 |
|   2007 |            23   |    19   |             -8.1 |
|   2008 |            38.5 |   -41.7 |            -15.2 |
|   2009 |            32.9 |    54.7 |            -12.8 |
|   2010 |            46.6 |    20.1 |             -6.7 |
|   2011 |            12.1 |     3.5 |            -17.9 |
|   2012 |             5.1 |    18.1 |             -7.5 |
|   2013 |             8.1 |    36.6 |             -3.8 |
|   2014 |            18.6 |    19.2 |             -4.5 |
|   2015 |            -5.3 |     9.4 |            -15.5 |
|   2016 |            24.8 |     7.1 |             -5.6 |
|   2017 |            27.1 |    32.7 |             -3.6 |
|   2018 |            11.7 |    -0.1 |             -9.4 |
|   2019 |            29.5 |    39   |             -5.5 |
|   2020 |           101.2 |    48.4 |            -11.2 |
|   2021 |            26.5 |    27.4 |             -6.3 |
|   2022 |             9.3 |   -32.6 |            -15.1 |
|   2023 |            29.3 |    54.9 |             -6.8 |
|   2024 |            30.6 |    25.6 |            -12.2 |
|   2025 |            75.2 |    20.8 |             -9.5 |
|   2026 |            12   |     4.4 |            -21.8 |

2006-26: {'cagr': np.float64(25.6), 'sharpe': np.float64(1.43), 'maxdd': np.float64(-21.8), 'qqq_cagr': np.float64(15.0), 'qqq_maxdd': np.float64(-53.4), 'years_beat_qqq': 12}

Verdict / facts: engine core 2006-26 CAGR 25.6%, Sharpe 1.43, max DD -21.8% vs QQQ 15.0% / -53.4%; beat QQQ in 12 of 21 years.
2026 YTD +12.0% vs QQQ +4.4%, BUT the deepest drawdown of the whole 2005-26 history happened in 2026 (-21.8%; old worst -17.9% in 2011).
2016-26 contains the MRD fit period (2025 +75% is not a forecast). Expect a lot less, and drawdowns of -20% are now proven possible in
today's regime (fits M22-M28: MRD weak in trending markets). No rule change; yardstick in the scorecard stays.
