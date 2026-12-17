"""17 Dec 2026 (run J): NEW data - Korea exports (FRED/OECD XTEXVA01KRM664N, monthly, value). Korea publishes month m exports on
day 1 of month m+1 (before the US open), a known early read of global chip/tech demand. Test: does export growth predict
SMH / QQQ / SPY / EEM over the rest of month m+1 (close of 1st trading day -> month-end close)? Halves 2001-13 / 2014-26.
Signals: yoy growth z, yoy acceleration (yoy - yoy 3m ago). Rule: in when acceleration > 0 (else cash), 0.03%/side."""
import io, urllib.request, numpy as np, pandas as pd, yfinance as yf
def fred(i):
    for sid in (i, i.replace("664N", "664S")):
        try:
            t = urllib.request.urlopen(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}", timeout=60).read().decode()
            s = pd.read_csv(io.StringIO(t), index_col=0, parse_dates=True).iloc[:, 0]
            return pd.to_numeric(s, errors="coerce").dropna(), sid
        except Exception as e: print("fred", sid, e)
x, sid = fred("XTEXVA01KRM664N")
yoy = np.log(x).diff(12); acc = yoy - yoy.shift(3)
px = yf.download(["SMH", "QQQ", "SPY", "EEM"], start="2000-06-01", auto_adjust=True, progress=False, threads=False)["Close"]
m = px.index.to_period("M"); first = px.groupby(m).apply(lambda d: d.iloc[0]); last = px.groupby(m).apply(lambda d: d.iloc[-1])
R = (last / first - 1)                       # rest of month after the release day close
sig = pd.DataFrame({"yoy": yoy, "acc": acc}); sig.index = sig.index.to_period("M") + 1   # month m data -> trade month m+1
D = R.join(sig, how="inner").dropna()
out = [f"# Korea exports -> rest-of-month returns (17 Dec 2026, run J)", "", f"Series {sid}, data to {x.index[-1]:%Y-%m}; "
       f"{len(D)} months {D.index[0]}..{D.index[-1]}. Beta t = slope of next return on the z-scored signal (OLS, monthly).", "",
       "| asset | half | beta yoy (bp/z) | t | beta acc (bp/z) | t | in-rule Sharpe | B&H Sharpe | in share |", "|---|---|---|---|---|---|---|---|---|"]
def tstat(y, z):
    z = (z - z.mean()) / z.std(); b = np.polyfit(z, y, 1)[0]; e = y - (b * z + y.mean()); se = e.std() / np.sqrt(len(y)) / z.std()
    return b * 1e4, b / se
for a in ["SMH", "QQQ", "SPY", "EEM"]:
    for lo, hi in (("2001-01", "2013-12"), ("2014-01", "2026-12")):
        d = D.loc[lo:hi, [a, "yoy", "acc"]].dropna()
        by, ty = tstat(d[a].values, d.yoy.values); ba, ta = tstat(d[a].values, d.acc.values)
        inn = d.acc > 0; r = d[a].where(inn, 0) - inn.astype(float).diff().abs().fillna(1) * 0.0003
        sh = lambda s: s.mean() / s.std() * np.sqrt(12)
        out.append(f"| {a} | {lo[:4]}-{hi[:4]} | {by:+.0f} | {ty:+.2f} | {ba:+.0f} | {ta:+.2f} | {sh(r):.2f} | {sh(d[a]):.2f} | {inn.mean():.0%} |")
open(__file__.replace(".py", ".md"), "w").write("\n".join(out) + "\n"); print("\n".join(out))
