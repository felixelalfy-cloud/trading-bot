"""13 Dec 2026 (worker, M7): Treasury month-end window with real money at IBKR (UCITS bond ETF, EUR account)?
Gross edge per month from m3_bond_monthend_wide (2016-26): long Treasuries (TLT-like) ~ (10.2 - (-1.5)) x 3 = ~35 bp excess
over cash-like days; 7-10y (IEF-like) ~ 25 bp. IBKR fixed pricing on European ETFs ~0.05% of value, min ~1.25 EUR per order
(+ spread ~0.05% each side on a liquid UCITS bond ETF). 2 orders per month."""
rows=[]
for acct in (1000,2000,5000,10000,25000):
    for name,gross_bp in (('long Treasury UCITS',35),('7-10y Treasury UCITS',25)):
        fee=max(1.25,0.0005*acct)*2/acct*1e4; spread=2*5
        net=gross_bp-fee-spread
        rows.append(f"| {acct:,} | {name} | {gross_bp} | {fee:.1f} | {spread} | {net:+.1f} | {net*12/100:+.2f} |")
md=["# M7: month-end Treasury window at IBKR (13 Dec 2026)\n","Whole account in the window, 2 orders/month. bp per month.\n",
    "| account EUR | ETF | gross bp | fees bp | spread bp | net bp/month | net %/yr |","|---|---|---|---|---|---|---|"]+rows+[
    "\nVerdict: at ~1,000 EUR the fees (25 bp) + spread eat the edge (net ~0). From ~5k EUR net ~+15..20 bp/month = ~2%/yr of the "
    "account for 3 days a month in bonds (Sharpe-wise good, absolute small). Also the window ends at the US close; Xetra closes "
    "17:30 Berlin (before it), London 17:30 UK - so the last day's flow is only partly captured in EU listings. Not for Felix now; "
    "paper only (Alpaca, sleeve tme)."]
open('m7_tme_ibkr.md','w').write('\n'.join(md)+'\n'); print('\n'.join(md))
