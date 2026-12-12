"""SEC Form 4 insider OPEN-MARKET PURCHASES (code P) from the SEC 'Insider Transactions Data Sets' (quarterly zips, 2006q1+)
(12 Dec 2026, worker). Keeps: filing date, issuer ticker/CIK, owner CIK (no names), relationship, title, trans date, shares,
price, value. Output: insider_buys.csv.gz"""
import io, os, sys, zipfile, requests, pandas as pd
from concurrent.futures import ThreadPoolExecutor
H = {"User-Agent": "trading-research felix-bot research@example.com"}
def one(qq):
    url = f"https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/{qq}_form345.zip"
    for k in range(3):
        try:
            r = requests.get(url, headers=H, timeout=300)
            if r.ok: break
        except Exception: pass
    else: print('FAIL', qq, file=sys.stderr); return None
    z = zipfile.ZipFile(io.BytesIO(r.content))
    rd = lambda n, cols: pd.read_csv(z.open(n), sep='\t', usecols=cols, dtype=str, on_bad_lines='skip', quoting=3)
    t = rd('NONDERIV_TRANS.tsv', ['ACCESSION_NUMBER', 'TRANS_DATE', 'TRANS_CODE', 'TRANS_SHARES', 'TRANS_PRICEPERSHARE', 'TRANS_ACQUIRED_DISP_CD'])
    t = t[(t.TRANS_CODE == 'P') & (t.TRANS_ACQUIRED_DISP_CD == 'A')]
    s = rd('SUBMISSION.tsv', ['ACCESSION_NUMBER', 'FILING_DATE', 'DOCUMENT_TYPE', 'ISSUERCIK', 'ISSUERTRADINGSYMBOL'])
    o = rd('REPORTINGOWNER.tsv', ['ACCESSION_NUMBER', 'RPTOWNERCIK', 'RPTOWNER_RELATIONSHIP', 'RPTOWNER_TITLE'])
    o = o.drop_duplicates('ACCESSION_NUMBER')
    d = t.merge(s, on='ACCESSION_NUMBER').merge(o, on='ACCESSION_NUMBER', how='left')
    d = d[d.DOCUMENT_TYPE.isin(['4', '4/A'])]
    print(qq, len(d), file=sys.stderr, flush=True)
    return d
qs = [f"{y}q{q}" for y in range(2006, 2027) for q in range(1, 5)]
with ThreadPoolExecutor(4) as ex: res = [x for x in ex.map(one, qs) if x is not None]
d = pd.concat(res, ignore_index=True)
for c in ['TRANS_SHARES', 'TRANS_PRICEPERSHARE']: d[c] = pd.to_numeric(d[c], errors='coerce')
d['value'] = d.TRANS_SHARES * d.TRANS_PRICEPERSHARE
d['FILING_DATE'] = pd.to_datetime(d.FILING_DATE, format='%d-%b-%Y', errors='coerce')
d['TRANS_DATE'] = pd.to_datetime(d.TRANS_DATE, format='%d-%b-%Y', errors='coerce')
d = d.drop(columns=['TRANS_CODE', 'TRANS_ACQUIRED_DISP_CD', 'DOCUMENT_TYPE'])
d.to_csv('insider_buys.csv.gz', index=False, compression='gzip')
print(len(d), d.FILING_DATE.min(), d.FILING_DATE.max(), file=sys.stderr)
