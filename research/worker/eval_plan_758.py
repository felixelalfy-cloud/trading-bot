"""6 Dec 2026 night: his real eval eval-x758 ($50,192, floor $48,000 static, target $53,000, ~10 trading days 7-18 Dec).
Question: fixed 6 MNQ vs FOMC-day handling vs ADAPTIVE size (resize each day from room/need/days left).
Trade source: his ORB 30 rule (cap-40 stop, 3R, one try/day) on NQ=F 5m last ~50 days (recent view) and mean forced to 0R (no-edge view).
FOMC day (Wed 9 Dec = day index 2) modelled as R - 0.25 (10-yr ORB Fed-day gap, orb_fomc.py). Commission $1.90/MNQ. Fail at window end = loss."""
import sys, math, numpy as np
src = open('research/worker/orb_stopw_recent.py').read().split("print(f'days")[0]
ns = {}; exec(src, ns)
rows = [ns['sim'](ns['BY'][d], d, 40) for d in ns['D']]
tr = [q for q in rows if q]
R = np.array([q['R'] for q in tr]); ST = np.array([q['st'] for q in tr]); P = len(tr) / len(rows)
print(f"days {len(rows)} trades {len(tr)} avgR {R.mean():+.2f} win {(R>0).mean():.0%} p_trade {P:.0%}")
FOMC = 2; NDAYS = 10; FLOOR = 48000; TGT = 53000

def size(policy, b, day):
    room, need, left = b - FLOOR, TGT - b, NDAYS - day
    if policy == 'fix6': return 6
    if policy == 'fix6_skipF': return 0 if day == FOMC else 6
    if policy == 'fix6_halfF': return 3 if day == FOMC else 6
    if policy == 'fix8': return 8
    if policy in ('need2', 'need3', 'fix6_late_need2'):
        wins = 3 if policy == 'need3' else 2
        if policy == 'fix6_late_need2' and left > 4: return 3 if day == FOMC else 6
        m = math.ceil(need / (wins * 3 * 40 * 2)); m = max(1, min(m, int(room // (40 * 2 + 1.9)), 30))
        return max(1, m // 2) if day == FOMC else m
    # adaptive: two 3R wins (40-pt stop -> $240/MNQ each) should cover the need; one stop may use at most k x room
    k = {'adapt50': 0.5, 'adapt35': 0.35, 'adapt35_late': 0.35 if left > 4 else 0.8}[policy]
    m_need = math.ceil(need / (2 * 3 * 40 * 2))
    m_room = int(k * room // (40 * 2 + 1.9))
    m = max(1, min(m_need, m_room, 30))
    return m // 2 if day == FOMC else m

def run(policy, shift, N=20000, seed=7):
    rng = np.random.default_rng(seed)
    Rs = R - R.mean() + shift if shift is not None else R
    ps = br = 0; ms = []
    for _ in range(N):
        b = 50192.20; res = None
        for d in range(NDAYS):
            m = size(policy, b, d)
            if m == 0 or rng.random() > P: continue
            i = rng.integers(len(Rs)); r = Rs[i] - (0.25 if d == FOMC else 0)
            ms.append(m)
            b += r * ST[i] * 2 * m - 1.9 * m
            if b <= FLOOR: res = 'b'; break
            if b >= TGT: res = 'p'; break
        ps += res == 'p'; br += res == 'b'
    return ps / N, br / N, np.mean(ms)

for pol in ['fix6', 'fix6_skipF', 'fix6_halfF', 'fix8', 'adapt50', 'adapt35', 'adapt35_late', 'need2', 'need3', 'fix6_late_need2']:
    a = run(pol, None); z = run(pol, 0.0)
    print(f"{pol:13s} recent pass {a[0]:5.1%} breach {a[1]:5.1%} (avg {a[2]:.1f} MNQ) | no-edge pass {z[0]:5.1%} breach {z[1]:5.1%}")
