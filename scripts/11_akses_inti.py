"""Status akses dan penerbit studi inti dari OpenAlex, Europe PMC (PMCID), dan penerbit; lalu unduh PDF akses terbuka."""
import pandas as pd, os, json, requests, time
from umum import DASAR
F = os.path.join(DASAR, '04_studi_inti'); o = pd.read_csv(os.path.join(F, '_pilihan.csv')); S = requests.Session(); S.headers['User-Agent'] = 'Mozilla/5.0'
kunci = os.environ.get('OPENALEX_API_KEY'); B = []
def ambil(u, **k):
    for i in range(3):
        try:
            x = S.get(u, timeout=25, **k)
            if x.ok: return x.json()
            if x.status_code == 404: return {}
        except Exception: pass
        time.sleep(2)
    return {}
for r in o.itertuples():
    p = {'api_key': kunci} if kunci else {}
    w = ambil(f'https://api.openalex.org/works/doi:{r.DOI}', params=p); m = ambil(f'https://api.crossref.org/works/{r.DOI}').get('message', {})
    e = (ambil('https://pmc.ncbi.nlm.nih.gov/tools/idconv/api/v1/articles/', params={'ids': r.DOI, 'format': 'json'}) or {}).get('records', [])
    pmc = next((z.get('pmcid') for z in e if z.get('pmcid')), None)
    B.append(dict(id=r.id, penerbit=m.get('publisher'), jurnal=(m.get('container-title') or [''])[0], vol=m.get('volume'), iss=m.get('issue'), hal=m.get('page') or m.get('article-number'), judul_crossref=(m.get('title') or [''])[0], status_OA=(w.get('open_access') or {}).get('oa_status'), PMCID=pmc, retraksi=w.get('is_retracted'),
        url_pdf=[l.get('pdf_url') for l in (w.get('locations') or []) if l.get('is_oa') and l.get('pdf_url')], url_oa=[l.get('landing_page_url') for l in (w.get('locations') or []) if l.get('is_oa')]))
    time.sleep(.2)
b = pd.DataFrame(B); b.to_json(os.path.join(F, '_akses.json'), orient='records', indent=1)
print(b[['id', 'penerbit', 'status_OA', 'PMCID', 'retraksi', 'url_pdf', 'url_oa']].to_string())
