"""Claude-free market watch: runs every 30 min in US hours on GitHub Actions, pushes to the phone via ntfy
only when something big happens. Alert levels (once per level per day): QQQ day move +-1.5/2.5/4 %,
30-min move +-1 %, VIX day change +15 %. State in state/market_alert.json."""
import datetime as dt, json, os, subprocess
from zoneinfo import ZoneInfo
import yfinance as yf

NY = ZoneInfo("America/New_York")
STATE = os.path.join(os.path.dirname(__file__), "..", "state", "market_alert.json")


def push(title, msg):
    t = os.environ.get("NTFY_TOPIC")
    print(title, "|", msg)
    if t:
        subprocess.run(["curl", "-s", "-m", "15", "-H", f"Title: {title}", "-H", "Priority: default", "-H", "Click: https://claude.ai/artifact/4YfrTBxwsAJfVjS9tQo8xu#inbox", "-d", msg,
                        f"https://ntfy.sh/{t}"], check=False, capture_output=True)


def main():
    now = dt.datetime.now(NY)
    try:
        st = json.load(open(STATE))
    except Exception:
        st = {}
    if st.get("date") != str(now.date()):
        st = {"date": str(now.date()), "hit": []}
    d = yf.download("QQQ", period="5d", interval="1d", progress=False, auto_adjust=False)
    m = yf.download("QQQ", period="1d", interval="5m", progress=False, auto_adjust=False)
    v = yf.download("^VIX", period="5d", interval="1d", progress=False, auto_adjust=False)
    if len(m) < 2 or len(d) < 2:
        return
    c = float(m["Close"].iloc[-1].iloc[0] if hasattr(m["Close"].iloc[-1], "iloc") else m["Close"].iloc[-1])
    closes = d["Close"].squeeze()
    prev = float(closes[closes.index.date < now.date()].iloc[-1])
    day = c / prev - 1
    mc = m["Close"].squeeze()
    m30 = c / float(mc.iloc[-7]) - 1 if len(mc) > 7 else 0.0
    vc = v["Close"].squeeze()
    vix_chg = float(vc.iloc[-1]) / float(vc.iloc[-2]) - 1
    alerts = []
    new = [f"day{'+' if day > 0 else '-'}{l}" for l in (0.015, 0.025, 0.04) if abs(day) >= l]
    new = [k for k in new if k not in st["hit"]]
    if new:
        st["hit"] += new[:-1]
        alerts.append((new[-1], f"QQQ {day:+.1%} today ({c:.2f})"))
    hb = now.strftime("%H") + ("a" if now.minute < 30 else "b")
    if abs(m30) >= 0.01 and f"m30{hb}" not in st["hit"]:
        alerts.append((f"m30{hb}", f"QQQ {m30:+.1%} in 30 min ({c:.2f})"))
    if vix_chg >= 0.15 and "vix" not in st["hit"]:
        alerts.append(("vix", f"VIX {vix_chg:+.0%} today ({float(vc.iloc[-1]):.1f}) - fear spike"))
    if alerts:
        push("Market alert " + now.astimezone(ZoneInfo("Europe/Berlin")).strftime("%H:%M"), "\n".join(a[1] for a in alerts)
             + "\nNo action needed for the eval unless a signal comes. Details: Argentina.")
        st["hit"] += [a[0] for a in alerts]
        json.dump(st, open(STATE, "w"), indent=1)
    else:
        print("quiet", f"day {day:+.2%} 30m {m30:+.2%} vix {vix_chg:+.0%}")


if __name__ == "__main__":
    main()
