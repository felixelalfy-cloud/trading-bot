"""17 Dec 2026 (worker, run O): NEW DATA - Wikipedia daily page views (Wikimedia REST API, from Jul 2015) for the PEAD names.
Ticker -> article from the 'List of S&P 500 companies' wikitext (current members only; removed names are skipped).
Polite: one request at a time, 1.5 s apart, back off 30-60 s on HTTP 429 (shared IP is rate-limited without a UA with contact).
Output: /tmp/claude-0/wiki_views.pkl (DataFrame date x ticker, user views, all access). Usage: python wiki_views_fetch.py"""
import os, re, json, time, subprocess, urllib.parse, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(H))
UA = 'FelixResearchBot/0.1 (https://github.com/felixelalfy-cloud/trading-bot; research)'
OUT = '/tmp/claude-0/wiki_views.pkl'

def get(url, tries=6):
    # curl, not urllib/requests: python clients got HTTP 429 at once from this IP while curl with the same UA got 200
    for k in range(tries):
        r = subprocess.run(['curl', '-s', '-m', '40', '-A', UA, '-w', '\n%{http_code}', url], capture_output=True, text=True)
        body, _, code = r.stdout.rpartition('\n')
        if code == '200': return body
        if code == '404': return None
        time.sleep(60 + 60 * k if code == "429" else 5)
    return None

def mapping():
    w = open('/tmp/claude-0/sp500.wiki').read() if os.path.exists('/tmp/claude-0/sp500.wiki') else \
        get('https://en.wikipedia.org/w/index.php?title=List_of_S%26P_500_companies&action=raw')
    m = {}
    for sym, art in re.findall(r'\{\{(?:NyseSymbol|NasdaqSymbol|CboeSymbol)\|([A-Z.]+)\}\}\s*\n\|\|\s*\[\[([^\]|]+)', w):
        m.setdefault(sym.replace('.', '-'), art.strip())
    return m

if __name__ == '__main__':
    cfg = json.load(open(os.path.join(ROOT, 'research/brute/live_tomorrow.json')))
    syms = sorted({s for st in cfg['strategies'] if st['kind'] == 'pead' for s in st['symbols']})
    m = mapping(); print(f'{len(m)} S&P articles mapped, {sum(s in m for s in syms)} of {len(syms)} PEAD names')
    have = pd.read_pickle(OUT) if os.path.exists(OUT) else pd.DataFrame()
    cols = {c: have[c] for c in have.columns}
    for s in syms:
        if s in cols or s not in m: continue
        art = urllib.parse.quote(m[s].replace(' ', '_'), safe='')
        t = get(f'https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/{art}/daily/20150701/20261216')
        time.sleep(1.5)
        if not t: print('miss', s, m[s], flush=True); continue
        it = json.loads(t).get('items', [])
        cols[s] = pd.Series({pd.Timestamp(x['timestamp'][:8]): x['views'] for x in it})
        if len(cols) % 25 == 0: pd.DataFrame(cols).to_pickle(OUT); print(len(cols), 'saved', flush=True)
    pd.DataFrame(cols).to_pickle(OUT); print('done', len(cols))
