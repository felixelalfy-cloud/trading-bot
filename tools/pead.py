"""12 Dec 2026 - PEAD (post-earnings drift) helper for the bf_live paper engine. PAPER ONLY.

Rule (research/mission/pead_real.md, pead_portfolio.md; 110 large caps, real earnings dates 2004-2026):
  reaction day = the first session after the earnings release (same day if released before noon NY, else next session)
  BUY at ~15:50 NY on the reaction day if  gap (today's open / previous close - 1) >= 5%
                                      and  price now > today's open   (the gap held)
                                      and  EPS surprise > 0
  HOLD 40 trading days, then sell at ~15:50 NY.
Evidence (after 0.10% round trip, excess vs SPY per trade): 2004-12 +2.8% (t 2.9), 2013-19 +3.1% (t 3.3), 2020-26 +2.5% (t 2.4).
Portfolio (10%/trade, max 10 open): alpha +5.2%/yr in 2004-12 and 2013-19 (t 1.9 / 2.6) but only +1.0%/yr (t 0.27) in 2020-26
-> the edge looks weaker lately. That is why this runs on PAPER as a forward test, not with money.
"""
from datetime import date, datetime
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")


def reaction_day(release_ts, trading_days):
    """release_ts: tz-aware (or naive = NY) timestamp of the earnings release. trading_days: sorted list of dates.
    Released before 12:00 NY -> that session (if it is a trading day, else the next one); otherwise the next session."""
    ts = release_ts if getattr(release_ts, "tzinfo", None) else release_ts.replace(tzinfo=NY)
    ts = ts.astimezone(NY)
    d = ts.date()
    after = ts.hour >= 12
    for td in trading_days:
        if (td > d) if after else (td >= d):
            return td
    return None


def signal(today, release_ts, trading_days, open_, prev_close, price, surprise, gap_min=0.05):
    """Return (ok, why). Pure function -> unit tested in tests/test_pead.py."""
    rd = reaction_day(release_ts, trading_days)
    if rd != today:
        return False, f"reaction day {rd}, not today"
    if surprise is None or not surprise == surprise:           # NaN check
        return False, "no EPS surprise yet"
    if surprise <= 0:
        return False, f"surprise {surprise:+.1f}% <= 0"
    if not prev_close or not open_ or not price:
        return False, "missing prices"
    gap = open_ / prev_close - 1
    if gap < gap_min:
        return False, f"gap {gap*100:+.1f}% < {gap_min*100:.0f}%"
    if price <= open_:
        return False, f"gap faded (price {price:.2f} <= open {open_:.2f})"
    return True, f"gap {gap*100:+.1f}%, held, surprise {surprise:+.1f}%"


def load_releases(symbols, today, log=print, lookback_days=6, workers=8):
    """yfinance earnings dates -> {sym: [(release_ts, surprise%), ...]} for releases in the last `lookback_days`.
    Never raises: a ticker that fails is skipped (logged). 12 Dec 2026 pm: fetched in parallel (346 names ~1 min -> seconds)
    so the engine's 15:50 steps are never delayed by the earnings download."""
    import yfinance as yf
    import pandas as pd
    from concurrent.futures import ThreadPoolExecutor
    errs = []

    def one(s):
        try:
            e = yf.Ticker(s).get_earnings_dates(limit=8)
            if e is None or not len(e):
                # 13 Dec 2026: yfinance returns None (no exception) when Yahoo's page comes back without the table -
                # seen for ~10 of 346 names under parallel load (all fine on a re-fetch). Count it as a fetch error so
                # the slow retry below covers it; otherwise a reaction-day stock could be skipped silently.
                errs.append((s, "empty earnings table"))
                return s, None
            rows = []
            for ts, r in e.iterrows():
                ts = pd.Timestamp(ts)
                ts = ts.tz_convert(NY) if ts.tzinfo else ts.tz_localize(NY)
                age = (today - ts.date()).days
                if 0 <= age <= lookback_days:
                    sp = r.get("Surprise(%)")
                    rows.append((ts.to_pydatetime(), float(sp) if sp == sp and sp is not None else None))
            return s, rows or None
        except Exception as ex:
            errs.append((s, ex))
            return s, None

    out = {}
    try:
        with ThreadPoolExecutor(max_workers=max(1, int(workers))) as ex:
            res = list(ex.map(one, symbols))
    except Exception as ex:                       # thread pool trouble -> plain loop
        log(f"PEAD parallel fetch failed ({ex}), sequential")
        res = [one(s) for s in symbols]
    for s, rows in res:
        if rows: out[s] = rows
    if errs and len(errs) <= max(10, len(symbols) // 2):     # throttled / flaky: one slow retry of the failed names
        import time as _t
        failed = [s for s, _ in errs]; errs.clear(); t_end = _t.time() + 90     # 13 Dec 2026: retry budget 90 s
        for i, s in enumerate(failed):
            if _t.time() > t_end:                                  # never delay the 15:50 steps much: rest counted as errors
                errs.extend((x, "retry budget") for x in failed[i:]); break
            _t.sleep(0.5); s2, rows = one(s)
            if rows: out[s2] = rows
    for s, ex in errs[:3]:
        log(f"PEAD earnings fetch failed {s}: {ex}")
    log(f"PEAD earnings: {len(out)} of {len(symbols)} symbols reported in the last {lookback_days} days ({len(errs)} fetch errors)")
    return out


def weight(open_, prev_close, surprise, p):
    """12 Dec 2026 (research/mission/pead_filters*.md): position size. Strong events (gap >= strong_gap OR surprise >= strong_sp)
    get p['w']; weaker ones get p['w_weak'] (defaults to p['w'] = no change). Unseen 246 names: strong +1.9%/40d (t 3.6)
    vs weak +0.3%; weekly-clustered diff t 1.9 (unseen) / 2.2 (live 107)."""
    w = float(p.get("w", 0.10)); ww = float(p.get("w_weak", w))
    try:
        gap = open_ / prev_close - 1
        strong = gap >= float(p.get("strong_gap", 0.10)) or (surprise is not None and surprise >= float(p.get("strong_sp", 10.0)))
    except Exception:
        return w
    return w if strong else ww
