"""Risk variable X  (added 6 Nov 2026)  -  how dangerous is today for Nasdaq/NQ?

X is a SIZE MULTIPLIER (0.25 .. 1.5): calm day > 1, stressed day < 1.
  X = clip( X_data * news_mult , 0.25, 1.5 )

X_data (pure numbers, known before/at the open, z-scored over the last 252 days, no look-ahead):
  vxn_lvl  : VXN level (Nasdaq-100 volatility index), last close
  semi_rel : chips weaker than the index over the last 3 days  = -(SMH 3-day return - QQQ 3-day return)
             (e.g. 2-4 Nov 2026: chips fell while the Nasdaq rose, before the 5 Nov -5.5% AI sell-off)
  gap      : |NQ futures now (pre-open) vs yesterday's 16:00 NY close|
  S = mean(z-scores);  X_data = clip(1 - 0.35*S, 0.25, 1.5)
Backtest (Dec 2024 - Nov 2026): S predicts the SIZE of the day's QQQ move (corr +0.37..+0.45 in both halves;
most-stressed fifth of days moved 1.5-1.9% vs 0.5-0.65% on the calmest fifth). It does NOT predict direction.

news_mult (0.5 .. 1.25): set by Claude in the market-watch run from today's news (policy/political shocks,
regulation, tariffs, elections, Fed, big earnings). Not backtestable; logged so it can be judged later.

Usage:  python tools/risk_x.py                       -> recompute X_data, keep today's news_mult (or 1.0)
        python tools/risk_x.py --news 0.6 --note "midterms: AI build-out fears, chips -5% premarket"
Writes ideas/risk_x.json and appends one line per day to logs/risk_x_log.csv.
"""
import argparse, json, os, datetime as dt
import numpy as np, pandas as pd, yfinance as yf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "ideas", "risk_x.json"); LOG = os.path.join(ROOT, "logs", "risk_x_log.csv")
ap = argparse.ArgumentParser(); ap.add_argument("--news", type=float); ap.add_argument("--note", default="")
ap.add_argument("--event_risk", type=float, help="0..1 Claude's judgment of a predictable policy/political/news hit to Nasdaq/AI/chips "
                "in the next 1-2 days (uses news, Polymarket/Kalshi odds, sector moves). Swing bot exposure x (1 - event_risk); "
                ">= 0.75 -> swing bot goes SHORT half a sleeve of QQQ (inverse leg).")
ap.add_argument("--event_dir", default="down", help="down (default) or up")
ap.add_argument("--event_note", default="")
a = ap.parse_args()

def z_last(s, n=252):
    s = s.dropna(); w = s.iloc[-n:]
    return float((s.iloc[-1] - w.mean()) / w.std()) if len(w) > 60 and w.std() > 0 else 0.0

d = yf.download(["^VXN", "SMH", "QQQ"], period="2y", interval="1d", progress=False, auto_adjust=True)["Close"]
rel3 = (d["SMH"].pct_change() - d["QQQ"].pct_change()).rolling(3).sum()
comp = {"vxn_lvl": z_last(d["^VXN"]), "semi_rel": z_last(-rel3)}
try:
    h = yf.download("NQ=F", period="60d", interval="1h", progress=False, auto_adjust=False)
    h.columns = [c[0] for c in h.columns]; h.index = h.index.tz_convert("America/New_York")
    closes = h[(h.index.strftime("%H:%M") == "15:00")].Close
    today = dt.datetime.now(dt.timezone.utc).astimezone(h.index.tz).date()
    prev_close = closes[closes.index.date < today].iloc[-1]
    gaps = []
    for day in sorted(set(closes.index.date))[-80:]:
        pre = h[(h.index.date == day) & (h.index.strftime("%H:%M") == "09:00")].Open
        pc = closes[closes.index.date < day]
        if len(pre) and len(pc): gaps.append(abs(pre.iloc[0] / pc.iloc[-1] - 1))
    now_gap = abs(h.Close.iloc[-1] / prev_close - 1)
    g = pd.Series(gaps[:-1] + [now_gap]); comp["gap"] = float((now_gap - g.mean()) / g.std()) if g.std() > 0 else 0.0
except Exception as e:
    comp["gap"] = 0.0; comp["gap_error"] = str(e)[:80]
S = float(np.mean([comp["vxn_lvl"], comp["semi_rel"], comp["gap"]]))
x_data = float(np.clip(1 - 0.35 * S, 0.25, 1.5))
today_s = str(dt.date.today())
old = json.load(open(OUT)) if os.path.exists(OUT) else {}
news = a.news if a.news is not None else (old.get("news_mult", 1.0) if old.get("date") == today_s else 1.0)
news = float(np.clip(news, 0.5, 1.25))
note = a.note or (old.get("news_note", "") if old.get("date") == today_s else "")
X = float(np.clip(x_data * news, 0.25, 1.5))
ev = a.event_risk if a.event_risk is not None else (old.get("event_risk", 0.0) if old.get("date") == today_s else 0.0)
ev = float(np.clip(ev, 0.0, 1.0))
ev_note = a.event_note or (old.get("event_note", "") if old.get("date") == today_s else "")
ev_dir = a.event_dir if a.event_risk is not None else (old.get("event_dir", "down") if old.get("date") == today_s else "down")
out = dict(date=today_s, updated_utc=dt.datetime.utcnow().strftime("%Y-%m-%d %H:%M"), X=round(X, 2), X_data=round(x_data, 2),
           S=round(S, 2), news_mult=news, news_note=note, event_risk=ev, event_dir=ev_dir, event_note=ev_note,
           swing_mult=round(1 - ev, 2), swing_inverse=(ev >= 0.75 and ev_dir == "down"), components={k: (round(v, 2) if isinstance(v, float) else v) for k, v in comp.items()},
           meaning="size multiplier: >1 calm, <1 stressed; predicts move SIZE, not direction")
os.makedirs(os.path.dirname(OUT), exist_ok=True); json.dump(out, open(OUT, "w"), indent=1)
os.makedirs(os.path.dirname(LOG), exist_ok=True); new = not os.path.exists(LOG)
with open(LOG, "a") as fh:
    if new: fh.write("date,utc,X,X_data,S,news_mult,event_risk,vxn_lvl,semi_rel,gap,note\n")
    fh.write(f"{today_s},{out['updated_utc']},{out['X']},{out['X_data']},{out['S']},{news},{ev},{comp['vxn_lvl']:.2f},{comp['semi_rel']:.2f},{comp['gap']:.2f},\"{(note + ' | ' + ev_note)[:160]}\"\n")
print(json.dumps(out, indent=1))
