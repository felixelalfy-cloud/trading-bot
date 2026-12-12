"""12 Dec 2026: endgame for the Top One Elite Access 50K evals (deadline ~18 Dec = 5 US trading days left).
Static fail line 48,000 (portal 'Breach Level'), pass at 53,000, no daily loss limit. One TREND1030-style trade per day.
Per-trade outcome model calibrated to the repo's 10-year NQ test of TREND1030 (+0.07..+0.16R/trade, n=2120, 3R target):
  target +3R with p_t, stop -1R with p_s, otherwise flat at the close with mean +0.3R (sd 0.6R).  Fees 2.40$/MNQ.
Question: which $ risk per trade maximises P(pass) within 5 trades, for each account?"""
import numpy as np
rng = np.random.default_rng(7)
def sim(bal, risk, days=5, p_t=0.24, p_s=0.56, n=200_000, stop_pts=200.0):
    mnq = max(1, round(risk / (stop_pts * 2)))           # contracts at a ~200-pt stop (NQ 10-day range ~800 -> 0.25x)
    r_usd = mnq * stop_pts * 2; fee = 2.4 * mnq
    eq = np.full(n, bal, float); done = np.zeros(n, bool); passed = np.zeros(n, bool)
    for d in range(days):
        u = rng.random(n); R = np.where(u < p_t, 3.0, np.where(u < p_t + p_s, -1.0, rng.normal(0.3, 0.6, n)))
        R = np.clip(R, -1, 3)
        live = ~done
        eq[live] += R[live] * r_usd - fee
        newp = live & (eq >= 53000); newf = live & (eq <= 48000)
        passed |= newp; done |= newp | newf
    return passed.mean(), mnq, r_usd
for name, bal in [("TOF334758", 50192.20), ("TOF334757", 48138.18)]:
    print(f"\n{name}: balance {bal:,.2f}, room to fail line {bal-48000:,.0f}, needs +{53000-bal:,.0f}")
    print(" MNQ | risk/trade | P(pass in 5 days)")
    best = None
    for mnq in range(1, 9):
        p, m, r = sim(bal, mnq * 400)
        print(f"  {m:>2} | ${r:>7,.0f}   | {p*100:5.1f}%")
        best = max(best or (0, 0), (p, m))
    print(f" -> best: {best[1]} MNQ, P(pass) ~{best[0]*100:.0f}%")
# sensitivity: worse edge (0 R) and better edge
for lab, pt, ps in [("edge 0R (coin flip)", 0.20, 0.62), ("edge +0.16R (test)", 0.24, 0.56), ("edge +0.3R", 0.27, 0.53)]:
    r = [sim(50192.2, m * 400, p_t=pt, p_s=ps)[0] for m in (1, 2, 3, 4)]
    print(f"758 {lab}: 1/2/3/4 MNQ -> " + " / ".join(f"{x*100:.0f}%" for x in r))

# ---- v2: risk capped by the room to the live fail line (equity incl. open trades), size re-fit after each trade ----
def sim2(bal, plan_mnq, days=5, p_t=0.24, p_s=0.56, n=200_000, stop_pts=200.0, buf=100):
    eq = np.full(n, bal, float); done = np.zeros(n, bool); passed = np.zeros(n, bool)
    for d in range(days):
        live = ~done
        room = eq - 48000 - buf
        mnq = np.clip(np.minimum(plan_mnq, np.floor(room / (stop_pts * 2))), 0, None)   # contracts that fit a full stop
        can = live & (mnq >= 1)
        # if even 1 MNQ does not fit a full stop, the stop is effectively at the fail line: tighter stop = room
        tight = live & (mnq < 1) & (room > 0)
        u = rng.random(n); R = np.clip(np.where(u < p_t, 3.0, np.where(u < p_t + p_s, -1.0, rng.normal(0.3, 0.6, n))), -1, 3)
        eq[can] += R[can] * mnq[can] * stop_pts * 2 - 2.4 * mnq[can]
        # tight: 1 MNQ with stop = room/2 pts -> noise stop; chance a 200-pt-stop winner survives a stop k times smaller ~ (k-ratio)
        k = np.where(tight, np.maximum(room, 1) / (stop_pts * 2), 1)        # fraction of a normal stop
        win_t = tight & (rng.random(n) < p_t * k)                            # crude: target odds shrink with the stop
        eq[tight & win_t] += 3 * stop_pts * 2
        eq[tight & ~win_t] -= room[tight & ~win_t] + buf
        newp = live & (eq >= 53000); newf = live & (eq <= 48000)
        passed |= newp; done |= newp | newf
    return passed.mean()
print("\nv2 (live fail line, size re-fit after each trade):")
for name, bal in [("TOF334758", 50192.20), ("TOF334757", 48138.18)]:
    print(name, " ".join(f"{m}MNQ:{sim2(bal, m)*100:.1f}%" for m in range(1, 7)))
