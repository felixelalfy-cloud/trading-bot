
TOF334758: balance 50,192.20, room to fail line 2,192, needs +2,808
 MNQ | risk/trade | P(pass in 5 days)
   1 | $    400   |   7.4%
   2 | $    800   |  33.2%
   3 | $  1,200   |  44.4%
   4 | $  1,600   |  51.0%
   5 | $  2,000   |  50.4%
   6 | $  2,400   |  33.8%
   7 | $  2,800   |  33.7%
   8 | $  3,200   |  34.0%
 -> best: 4 MNQ, P(pass) ~51%

TOF334757: balance 48,138.18, room to fail line 138, needs +4,862
 MNQ | risk/trade | P(pass in 5 days)
   1 | $    400   |   0.3%
   2 | $    800   |   9.1%
   3 | $  1,200   |  17.0%
   4 | $  1,600   |  21.6%
   5 | $  2,000   |  29.0%
   6 | $  2,400   |  29.2%
   7 | $  2,800   |  29.3%
   8 | $  3,200   |  29.4%
 -> best: 8 MNQ, P(pass) ~29%
758 edge 0R (coin flip): 1/2/3/4 MNQ -> 4% / 25% / 36% / 43%
758 edge +0.16R (test): 1/2/3/4 MNQ -> 7% / 33% / 45% / 51%
758 edge +0.3R: 1/2/3/4 MNQ -> 10% / 39% / 50% / 56%

v2 (live fail line, size re-fit after each trade):
TOF334758 1MNQ:7.5% 2MNQ:30.9% 3MNQ:42.1% 4MNQ:37.8% 5MNQ:32.6% 6MNQ:32.3%
TOF334757 1MNQ:0.0% 2MNQ:0.4% 3MNQ:0.5% 4MNQ:0.5% 5MNQ:0.4% 6MNQ:0.4%
Traceback (most recent call last):
  File "<stdin>", line 2, in <module>
  File "<string>", line 1
    : risk capped by the room to the live fail line (equity incl. open trades), size re-fit after each trade ----
    ^
SyntaxError: invalid syntax
758 at 125-pt stops: 2MNQ($500):15.8% 3MNQ($750):30.0% 4MNQ($1,000):42.0% 5MNQ($1,250):41.5% 6MNQ($1,500):38.2%
758 at 200-pt stops: 2MNQ($800):30.7% 3MNQ($1,200):42.0% 4MNQ($1,600):37.6% 5MNQ($2,000):32.7% 6MNQ($2,400):32.3%
