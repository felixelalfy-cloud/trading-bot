"""12 Dec 2026: read-only IBKR Flex parser + drift suggestions (synthetic statement, no real data)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import ibkr_flex as f
ok = True
def check(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
X = """<FlexQueryResponse queryName="t" type="AF"><FlexStatements count="1">
<FlexStatement accountId="U0000000" fromDate="20261211" toDate="20261211" whenGenerated="20261212;010000">
<OpenPositions>
<OpenPosition symbol="LYMS" position="1" markPrice="100" positionValue="100" currency="EUR" fxRateToBase="1" levelOfDetail="SUMMARY"/>
<OpenPosition symbol="DTLA" position="10" markPrice="4" positionValue="40" currency="USD" fxRateToBase="0.9" levelOfDetail="SUMMARY"/>
</OpenPositions>
<CashReport><CashReportCurrency currency="BASE_SUMMARY" endingCash="864"/><CashReportCurrency currency="EUR" endingCash="864"/></CashReport>
</FlexStatement></FlexStatements></FlexQueryResponse>"""
a = f.parse(X)
check("NAV = 864 + 100 + 36 = 1000", abs(a["nav"] - 1000) < 1e-9)
check("USD position converted to base", abs(a["positions"]["DTLA"]["value_base"] - 36) < 1e-9)
check("no account id kept", "U0000000" not in str(a))
s = f.drift(a, {"LYMS": 0.16, "XEON": 0.84})
check("LYMS 10% vs 16% target inside 10-pt band -> no LYMS order", not [o for o in s if o["sym"] == "LYMS"])
check("XEON needs price -> suggestion without qty", [o for o in s if o["sym"] == "XEON" and o["qty"] is None and o["side"] == "BUY"])
s = f.drift(a, {"LYMS": 0.50})
lm = [o for o in s if o["sym"] == "LYMS"]
check("LYMS 10% -> 50%: buy 3 shares (395 EUR usable / 100)", lm and lm[0]["qty"] == 3 and lm[0]["side"] == "BUY")
s = f.drift(a, {"LYMS": 0.0}, band=0.05)
check("target 0 -> sell all 1 LYMS", [o for o in s if o["sym"] == "LYMS" and o["side"] == "SELL" and o["qty"] == 1])
check("report runs", "NAV 1,000.00" in f.report(a, {"LYMS": 0.5}))
# 17 Dec 2026 (M5 step 2): statement -> option D ticket arguments
x = f.optd_args(a)
check("optd_args whole shares: LYMS held, DTLA outside option D, cash 864", x["held"] == {"LYMS": 1.0} and x["other"] == ["DTLA"] and not x["frac"] and abs(x["cash"] - 864) < 1e-9)
Y = X.replace('symbol="LYMS" position="1"', 'symbol="XNAS" position="3.247"').replace('symbol="DTLA" position="10"', 'symbol="XEON" position="5.372"')
y = f.optd_args(f.parse(Y))
check("optd_args fractional: XNAS/XEON held, frac on", y["frac"] and set(y["held"]) == {"XNAS", "XEON"} and abs(y["held"]["XNAS"] - 3.247) < 1e-9)
import optd_ticket as ot
w = {"QQQ": 0.184, "TLT": 0.0, "GLD": 0.0, "SHY": 0.816}
px = {"XNAS": 56.21, "IS04": 4.0, "4GLD": 80.0, "XEON": 151.12}
t, _ = ot.ticket(w, px, 1000, {"XNAS": 3.247, "XEON": 5.372}, 2.0, frac=True)
check("ticket from real fractional holdings on target -> no orders", (t.order == "-").all())
t, _ = ot.ticket({"QQQ": 0.5, "TLT": 0.0, "GLD": 0.0, "SHY": 0.5}, px, 1000, {"XNAS": 3.247, "XEON": 5.372}, 2.0, frac=True)
check("Nasdaq target 18% -> 50%: BUY XNAS, SELL XEON", t.set_index("sym").order["XNAS"].startswith("BUY") and t.set_index("sym").order["XEON"].startswith("SELL"))
# review 17 Dec: whole LYMS next to fractional XEON -> LYMS sold, its value counted as cash
Z = X.replace('symbol="DTLA" position="10" markPrice="4" positionValue="40" currency="USD" fxRateToBase="0.9"', 'symbol="XEON" position="5.372" markPrice="151" positionValue="811.17" currency="EUR" fxRateToBase="1"')
z = f.optd_args(f.parse(Z))
check("mixed LYMS + fractional XEON: frac on, LYMS converted, cash 864 + 100", z["frac"] and "LYMS" in z["convert"] and "LYMS" not in z["held"] and abs(z["cash"] - 964) < 1e-6)
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
