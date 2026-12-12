"""12 Dec 2026 pm (worker, M7): PEAD on German large caps (DAX + part of MDAX) - something Felix could trade at IBKR in EUR
(no KID issue for shares, Xetra hours = his hours). yfinance earnings dates (2014+) + surprise; reaction day = release day if
released before 09:00 Berlin, else next Xetra session. Live rule (gap >= 5%, close > open, beat), strong = gap >= 10% or
surprise >= 10%. Event edge = 40d excess vs DAX minus the any-day baseline. Portfolio: K = 2/3 slots, 0.25%/side, entry at
the reaction-day close (Xetra 17:30) or next open. Pass = event t >= 2 and portfolio Sharpe >= 0.8 in both halves."""
import os, numpy as np, pandas as pd, yfinance as yf
from concurrent.futures import ThreadPoolExecutor
from lib import stats, alpha
U = """ADS AIR ALV BAS BAYN BEI BMW BNR CBK CON 1COV DTG DBK DB1 DHL DTE EOAN FRE HNR1 HEI HEN3 IFX MBG MRK MTX MUV2 P911 PAH3 QIA RHM
RWE SAP SRT3 SIE ENR SHL SY1 VOW3 VNA ZAL PUM LEG HFG KGX EVK FME LHA TKA NEM G1A BOSS UTDI WCH AIXA SAX SDF HOT FRA FPE3 DUE JEN KBX TLX""".split()
U = [u + ".DE" for u in U]; B = "^GDAXI"
def one(s):
    try: return s, yf.Ticker(s).get_earnings_dates(limit=60)
    except Exception: return s, None
with ThreadPoolExecutor(8) as ex: ED = dict(ex.map(one, U))
px = yf.download(U + [B], start="2013-06-01", end="2026-12-12", auto_adjust=True, progress=False)
O, C = px["Open"], px["Close"]; idx = C[B].dropna().index; O = O.reindex(idx); C = C.reindex(idx); days = list(idx.date)
f40 = C.shift(-40) / C - 1; exr = f40.sub(f40[B], axis=0) * 100
ev = []
for s, e in ED.items():
    if e is None or s not in C.columns: continue
    for ts, r in e.iterrows():
        sp = r.get("Surprise(%)")
        if sp is None or not (sp == sp): continue
        t = pd.Timestamp(ts); t = (t.tz_convert("Europe/Berlin") if t.tzinfo else t.tz_localize("America/New_York").tz_convert("Europe/Berlin"))
        d0 = t.date(); same = t.hour < 9
        cand = [d for d in days if (d >= d0 if same else d > d0)]
        if not cand: continue
        i = days.index(cand[0])
        if i == 0 or i + 41 >= len(days): continue
        o, c, pc = O[s].iloc[i], C[s].iloc[i], C[s].iloc[i - 1]
        if not (o == o and c == c and pc == pc) or pc <= 0: continue
        gap = o / pc - 1
        if gap >= 0.05 and c > o and sp > 0:
            ev.append(dict(sym=s, day=pd.Timestamp(days[i]), i=i, gap=gap * 100, sp=sp, strong=gap >= 0.10 or sp >= 10, x40=exr[s].iloc[i] - 0.5))
E = pd.DataFrame(ev); names = [s for s in U if s in exr.columns]
rows = []
for per, (a, b) in {"2014-19": ("2014", "2019"), "2020-26": ("2020", "2026"), "all": ("2014", "2026")}.items():
    base = np.nanmean(exr.loc[a:b, names].values); g0 = E[(E.day >= a) & (E.day <= b + "-12-31")]
    for k, g in [("all", g0), ("strong", g0[g0.strong]), ("weak", g0[~g0.strong])]:
        w = g.groupby(g.day.dt.to_period("W")).x40.mean() - base
        rows.append(dict(period=per, events=k, n=len(g), names=g.sym.nunique(), edge=round(g.x40.mean() - base, 2), baseline=round(base, 2),
                         t=round(w.mean() / w.std() * np.sqrt(len(w)), 2) if len(w) > 2 else None))
T1 = pd.DataFrame(rows)
R = C.pct_change(); Cv = C.values; Ov = O.values; col = {c: k for k, c in enumerate(C.columns)}
def sim(K, entry, evs, cost=0.0025, hold=40):
    w = 1.0 / K; out = np.zeros(len(idx)); op = []; pend = []
    byday = {}
    for _, e in evs.sort_values(["i", "gap"], ascending=[True, False]).iterrows(): byday.setdefault(e.i, []).append(col[e.sym])
    for i in range(len(idx)):
        r = 0.0; keep = []
        for s, i0, last in op:
            c = Cv[i, s]
            if np.isfinite(c) and np.isfinite(last): r += w * (c / last - 1)
            if i - i0 >= hold: r -= w * cost
            else: keep.append((s, i0, c if np.isfinite(c) else last))
        op = keep
        if entry == "open":
            for s in pend:
                if len(op) < K and all(p[0] != s for p in op) and np.isfinite(Ov[i, s]):
                    r += w * (Cv[i, s] / Ov[i, s] - 1) - w * cost; op.append((s, i, Cv[i, s]))
            pend = []
        for s in byday.get(i, []):
            if entry == "close":
                if len(op) < K and all(p[0] != s for p in op): op.append((s, i, Cv[i, s])); r -= w * cost
            else: pend.append(s)
        out[i] = r
    return pd.Series(out, index=idx)
rows = []
for nm, evs in [("all events", E), ("strong only", E[E.strong])]:
    for K in (2, 3):
        for entry in ("close", "open"):
            r = sim(K, entry, evs)
            for per, a, b in [("2014-19", "2014", "2019"), ("2020-26", "2020", "2026")]:
                x = r.loc[a:b]; rows.append(dict(events=nm, K=K, entry=entry, period=per, **stats(x), **alpha(x, R[B].loc[a:b])))
for per, a, b in [("2014-19", "2014", "2019"), ("2020-26", "2020", "2026")]:
    rows.append(dict(events="DAX hold", period=per, **stats(R[B].loc[a:b])))
T2 = pd.DataFrame(rows)
md = ["# PEAD on German large caps for IBKR (12 Dec 2026 pm, worker)", "", f"{len(U)} names, {E.sym.nunique()} with events, {len(E)} events. x40 after 0.5% round trip.", "",
      "## Event edge vs DAX (minus any-day baseline)", "", T1.to_markdown(index=False), "", "## Portfolio (whole account, 0.25%/side)", "", T2.to_markdown(index=False)]
open("m7_pead_dax.md", "w").write("\n".join(md)); print("\n".join(md))
