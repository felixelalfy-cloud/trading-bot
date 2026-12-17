"""12 Dec 2026 (mission M5): READ-ONLY IBKR bridge, step 1 = parse an IBKR Flex Query statement (XML) and compare the account
with a target mix (option D of the IBKR plan). Sends NO orders, has no login, needs no keys.

How the statement gets here (Felix sets it up once, see the IBKR plan doc):
  Client Portal -> Performance & Reports -> Flex Queries -> Activity Flex Query with sections
  "Open Positions" (symbol, position, markPrice, positionValue, currency) and "Cash Report" (endingCash), format XML,
  delivered daily by email. The worker reads the attachment from Felix's mailbox and runs this parser in its own sandbox.
PRIVACY: the account id and amounts are personal data. This script never writes them into the repo; its output is meant
for Felix's private Drive doc. It drops the accountId attribute on purpose.

Usage: python tools/ibkr_flex.py statement.xml [--target LYMS=0.16,XEON=0.84] [--fee 1.40] [--band 0.10]
       python tools/ibkr_flex.py statement.xml --optd [--preview]   (option D ticket from the real holdings, 17 Dec 2026)
"""
import os, sys, argparse, xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def parse(xml_text):
    """-> dict(nav=float, cash=float, positions={sym: dict(qty, price, value, ccy)}, date=str)"""
    root = ET.fromstring(xml_text)
    st = root.find(".//FlexStatement")
    if st is None: raise ValueError("no FlexStatement in file")
    pos = {}
    for p in st.iter("OpenPosition"):
        if p.get("levelOfDetail", "SUMMARY") not in ("SUMMARY", ""): continue
        sym = p.get("symbol"); qty = float(p.get("position") or 0)
        if not sym or qty == 0: continue
        price = float(p.get("markPrice") or 0); value = float(p.get("positionValue") or qty * price)
        fx = float(p.get("fxRateToBase") or 1)
        pos[sym] = dict(qty=qty, price=price, value_base=value * fx, ccy=p.get("currency", ""))
    cash = 0.0
    for c in st.iter("CashReportCurrency"):
        if c.get("currency") == "BASE_SUMMARY": cash = float(c.get("endingCash") or 0); break
    else:
        cash = sum(float(c.get("endingCash") or 0) for c in st.iter("CashReportCurrency"))
    nav = cash + sum(v["value_base"] for v in pos.values())
    return dict(nav=nav, cash=cash, positions=pos, date=st.get("toDate") or st.get("whenGenerated", ""))


def drift(acct, target, fee=1.40, band=0.10, buffer=5.0):
    """Order suggestions to move toward `target` weights ({sym: w}); only where |weight gap| > band. Whole shares.
    Returns list of dict(sym, side, qty, est_value, why). Ideas for Felix only - never sent anywhere."""
    nav = acct["nav"]; out = []
    if nav <= 0: return out
    syms = set(target) | set(acct["positions"])
    for s in sorted(syms):
        p = acct["positions"].get(s); cur = (p["value_base"] if p else 0.0) / nav; tw = float(target.get(s, 0.0))
        gap = tw - cur
        if abs(gap) <= band: continue
        price = p["price"] if p else None
        if not price: out.append(dict(sym=s, side="BUY" if gap > 0 else "SELL", qty=None, est_value=round(gap * nav, 2), why=f"weight {cur:.0%} -> {tw:.0%} (price needed)")); continue
        usable = gap * nav - (buffer if gap > 0 else 0)
        qty = int(abs(usable) // price)
        if gap < 0 and p: qty = min(qty if tw > 0 else int(p["qty"]), int(p["qty"]))
        if qty < 1: continue
        out.append(dict(sym=s, side="BUY" if gap > 0 else "SELL", qty=qty, est_value=round(qty * price, 2),
                        why=f"weight {cur:.0%} -> {tw:.0%}, fee ~{fee:.2f} = {fee / max(qty * price, 1):.2%}"))
    sells = [o for o in out if o["side"] == "SELL"]; buys = [o for o in out if o["side"] == "BUY"]
    return sells + buys          # sell first so the cash exists


def report(acct, target=None, **kw):
    lines = [f"IBKR statement {acct['date']}: NAV {acct['nav']:,.2f} (base), cash {acct['cash']:,.2f} ({acct['cash'] / acct['nav']:.0%})" if acct["nav"] else "empty account"]
    for s, p in sorted(acct["positions"].items()):
        lines.append(f"  {s}: {p['qty']:g} x {p['price']:.2f} {p['ccy']} = {p['value_base']:,.2f} ({p['value_base'] / acct['nav']:.0%})")
    if target:
        sug = drift(acct, target, **kw)
        lines.append("Suggested orders (Felix decides and places them himself, LIMIT, DAY):" if sug else "No order needed (all weights inside the band).")
        for o in sug: lines.append(f"  {o['side']} {o['qty']} {o['sym']} (~{o['est_value']:,.2f}) - {o['why']}")
    return "\n".join(lines)


def optd_args(acct):
    """17 Dec 2026 (run K, M5 step 2): statement -> arguments for tools/optd_ticket.py, so the monthly option D ticket starts from
    what is REALLY held. Returns dict(held={UCITS: shares}, cash=EUR, frac=bool, other=[symbols outside option D],
    convert={sym: (qty, value)}). frac = True if the account holds XNAS (the fraction-eligible Nasdaq line) or any fractional
    quantity. Mixed case (whole LYMS next to fractional lines): LYMS is to be SOLD and its value is counted as cash, so the
    fractional ticket does not double the Nasdaq leg (independent review 17 Dec). Positions outside option D are left alone."""
    import optd_ticket as ot
    whole = {v[0] for v in ot.MAP.values()}; fr = {v[0] for v in ot.MAP_FRAC.values()}
    held, other, convert = {}, [], {}
    for sym, p in acct["positions"].items():
        if sym in whole | fr: held[sym] = p["qty"]
        else: other.append(sym)
    frac = any(s in fr - whole for s in held) or any(abs(q - round(q)) > 1e-9 for q in held.values())
    cash = acct["cash"]
    if frac:
        for s in [s for s in held if s not in fr]:          # whole-only line (LYMS) next to fractional ones -> sell, use as cash
            convert[s] = (held.pop(s), acct["positions"][s]["value_base"]); cash += convert[s][1]
    return dict(held=held, cash=cash, frac=frac, other=sorted(other), convert=convert)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("xml"); ap.add_argument("--target", default="")
    ap.add_argument("--fee", type=float, default=1.40); ap.add_argument("--band", type=float, default=0.10)
    ap.add_argument("--optd", action="store_true", help="print the option D ticket from the real holdings (month-end signal)")
    ap.add_argument("--preview", action="store_true", help="with --optd: signal at the last close instead of the last month-end")
    a = ap.parse_args()
    acct = parse(open(a.xml).read())
    if a.optd:
        import optd_ticket as ot
        x = optd_args(acct)
        print(report(acct))
        if x["other"]: print("Not part of option D (left alone, not counted): " + ", ".join(x["other"]))
        for sym, (q, v) in x["convert"].items():
            print(f"FIRST: SELL {q:g} {sym} (~{v:,.2f} EUR; whole-share line next to fractional ones, its value is counted as cash below)")
        print(ot.report(acct["nav"], x["held"], x["cash"], a.preview, x["frac"]))
        return
    tgt = {k: float(v) for k, v in (x.split("=") for x in a.target.split(",") if x)} if a.target else None
    print(report(acct, tgt, fee=a.fee, band=a.band))


if __name__ == "__main__":
    main()
