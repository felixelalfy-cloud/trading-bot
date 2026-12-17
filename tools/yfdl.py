"""17 Dec 2026 (run J): yfinance download with retries for the nightly shadows. A threaded multi-symbol download can silently drop
a symbol ('database is locked' in yfinance's tz cache, seen 17 Dec on SHY) -> a shadow then crashes or prints a wrong number.
full(syms, ...) returns the usual multi-column frame (Open/High/Low/Close...), retried until every symbol has Close data."""
import time
import pandas as pd


def full(syms, tries=3, wait=2.0, **kw):
    import yfinance as yf
    syms = list(syms); out = None
    for i in range(tries):
        try:
            d = yf.download(syms, auto_adjust=kw.pop("auto_adjust", True), progress=False, threads=False, **kw)
            c = d["Close"]
            if isinstance(c, pd.Series): c = c.to_frame(syms[0])
            if all(s in c.columns and c[s].notna().any() for s in syms): return d
            out = d; print("yfdl: missing", [s for s in syms if s not in c.columns or not c[s].notna().any()], "try", i + 1)
        except Exception as e:
            print("yfdl retry", i + 1, e)
        time.sleep(wait * (i + 1))
    if out is None: raise RuntimeError(f"yfdl: no data for {syms}")
    return out


def close(syms, **kw):
    c = full(syms, **kw)["Close"]
    return c.to_frame(list(syms)[0]) if isinstance(c, pd.Series) else c
