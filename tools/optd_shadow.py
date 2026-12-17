"""12 Dec 2026 (mission M7): SHADOW forward test of IBKR option D (no orders anywhere). Rule frozen 12 Dec 2026:
month-end: Nasdaq part = 50% x min(1, 15% / 21d vol of QQQ), rest of it money market; rotation part = 50% in the better of
TLT/GLD by 126d return if > 0, else money market; trade a weight only if it moved > 10 pts. US ETF proxies (QQQ, TLT, GLD, SHY)
for the UCITS twins. Costs: 1.40 EUR per ticket on a 1,000 EUR account + 0.05% spread. Returns since START vs QQQ."""
import sys, numpy as np, pandas as pd
START = "2026-12-14"


def weights(px):
    R = px.pct_change(); idx = px.index
    vol = R["QQQ"].rolling(21).std() * np.sqrt(252); mom = px / px.shift(126) - 1
    me = [idx[idx <= d][-1] for d in px.resample("ME").last().index if idx[idx <= d].size]
    rows = {}
    for d in me:
        q = min(1.0, 0.15 / vol.loc[d]) if vol.loc[d] > 0 else 0.0
        w = {"QQQ": 0.5 * q, "TLT": 0.0, "GLD": 0.0, "SHY": 0.5 * (1 - q)}
        m = mom.loc[d, ["TLT", "GLD"]].dropna(); m = m[m > 0]
        if len(m): w[m.idxmax()] += 0.5
        else: w["SHY"] += 0.5
        rows[d] = w
    return pd.DataFrame(rows).T


def run(px, start=START, band=0.10, acct=1000.0, fee=1.40, spread=0.0005):
    T = weights(px); held = None; out = []; tk = {}
    for d, w in T.iterrows():
        if held is None: held = w.copy(); tk[d] = int((w > 0).sum())
        else:
            ch = (w - held).abs() > band; ch["SHY"] = False
            if ch.any(): held[ch] = w[ch]; held["SHY"] = max(0.0, 1 - held.drop("SHY").sum()); tk[d] = int(ch.sum()) + 1
        out.append(held.copy())
    W = pd.DataFrame(out, index=T.index).reindex(px.index).ffill().shift(1).fillna(0)
    R = px.pct_change().fillna(0)
    r = (W * R[W.columns]).sum(axis=1) - W.diff().abs().sum(axis=1).fillna(0) * spread
    r = r - pd.Series(tk).reindex(px.index).fillna(0).shift(1).fillna(0) * fee / acct
    return r.loc[start:], W.loc[start:], R["QQQ"].loc[start:]


def download(syms, tries=3, **kw):
    """17 Dec 2026 (run J): yfinance with retries. A threaded download can drop one symbol ('database is locked' in the
    tz cache) -> the close frame lost SHY and optd_ticket crashed (IndexError). Retry until every symbol has data."""
    import time, yfinance as yf
    out = None
    for i in range(tries):
        try:
            c = yf.download(list(syms), auto_adjust=True, progress=False, threads=False, **kw)["Close"]
            if isinstance(c, pd.Series): c = c.to_frame(list(syms)[0])
            if all(s in c.columns and c[s].notna().any() for s in syms): return c
            out = c
        except Exception as e:
            print("download retry", i + 1, e)
        time.sleep(2 * (i + 1))
    if out is None: raise RuntimeError(f"no data for {list(syms)}")
    return out


def report(px=None, start=START):
    if px is None:
        px = download(["QQQ", "TLT", "GLD", "SHY"], start="2025-01-01")
    r, W, q = run(px, start)
    if len(r) == 0: return "Option D shadow: starts " + start + " (no data yet)."
    eq = (1 + r).cumprod(); qe = (1 + q).cumprod()
    w = W.iloc[-1].round(2).to_dict()
    return (f"Option D shadow since {start} ({len(r)} days): {(eq.iloc[-1]-1)*100:+.2f}% (QQQ {(qe.iloc[-1]-1)*100:+.2f}%), "
            f"max DD {((eq/eq.cummax())-1).min()*100:.1f}%. Current weights: {w}")


if __name__ == "__main__":
    print(report(start=sys.argv[1] if len(sys.argv) > 1 else START))
