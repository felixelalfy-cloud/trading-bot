# PEAD x FINRA short interest (13 Dec 2026, run G)

Data: FINRA consolidatedShortInterest API (api.finra.org, free, 2020-26, twice a month), lagged 10 days after settlement (publication). x40 = 40d excess vs SPY (%) from the event file. Quarter-clustered t.


## live 107, all |gap|>=5 up events, split by dtc (n 426)

| period | low x40 (n) | mid | high | high-low | t_cl |
|---|---|---|---|---|---|
| 2018-02..2022-06 | +0.71 (69) | +0.18 | +1.54 (65) | +0.83 | -0.18 |
| 2022-06..2026-12 | +4.01 (73) | +0.56 | +0.67 (77) | -3.34 | -1.41 |

## live 107, all |gap|>=5 up events, split by chg (n 426)

| period | low x40 (n) | mid | high | high-low | t_cl |
|---|---|---|---|---|---|
| 2018-02..2022-06 | +0.90 (53) | +0.24 | +1.57 (59) | +0.67 | -0.62 |
| 2022-06..2026-12 | +2.49 (89) | +0.47 | +1.71 (83) | -0.78 | -0.67 |

## live 107, rule fired (gap>=5, held, surprise>0), split by dtc (n 174)

| period | low x40 (n) | mid | high | high-low | t_cl |
|---|---|---|---|---|---|
| 2018-02..2022-06 | +0.85 (26) | +0.44 | +5.09 (33) | +4.24 | -0.49 |
| 2022-06..2026-12 | +6.56 (32) | +2.09 | +2.20 (25) | -4.37 | -1.67 |

## live 107, rule fired (gap>=5, held, surprise>0), split by chg (n 174)

| period | low x40 (n) | mid | high | high-low | t_cl |
|---|---|---|---|---|---|
| 2018-02..2022-06 | -0.53 (25) | +4.98 | +3.14 (26) | +3.68 | +1.40 |
| 2022-06..2026-12 | +5.46 (33) | +0.92 | +4.34 (32) | -1.11 | +0.67 |

## wide 239, all |gap|>=5 up events, split by dtc (n 988)

| period | low x40 (n) | mid | high | high-low | t_cl |
|---|---|---|---|---|---|
| 2018-02..2022-06 | -1.64 (128) | +1.88 | +1.00 (155) | +2.64 | +1.40 |
| 2022-06..2026-12 | -0.04 (202) | +0.18 | -0.08 (174) | -0.05 | +0.22 |

## wide 239, all |gap|>=5 up events, split by chg (n 988)

| period | low x40 (n) | mid | high | high-low | t_cl |
|---|---|---|---|---|---|
| 2018-02..2022-06 | +0.22 (128) | +0.69 | +0.45 (149) | +0.23 | -0.66 |
| 2022-06..2026-12 | -0.18 (202) | +0.30 | -0.04 (180) | +0.13 | +0.15 |

## wide 239, rule fired (gap>=5, held, surprise>0), split by dtc (n 462)

| period | low x40 (n) | mid | high | high-low | t_cl |
|---|---|---|---|---|---|
| 2018-02..2022-06 | -2.04 (62) | +3.58 | +2.31 (80) | +4.35 | +2.35 |
| 2022-06..2026-12 | +0.15 (92) | +0.05 | -0.65 (74) | -0.80 | -0.45 |

## wide 239, rule fired (gap>=5, held, surprise>0), split by chg (n 462)

| period | low x40 (n) | mid | high | high-low | t_cl |
|---|---|---|---|---|---|
| 2018-02..2022-06 | +0.13 (62) | +1.61 | +2.01 (70) | +1.88 | +0.21 |
| 2022-06..2026-12 | -0.49 (92) | +0.15 | +0.02 (84) | +0.51 | +0.20 |
