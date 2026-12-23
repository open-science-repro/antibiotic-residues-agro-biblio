"""PDF studi inti -> teks per halaman (penanda halaman PDF) dan pencocokan judul + DOI. Jalankan ulang setiap ada PDF baru."""
import pandas as pd, os, re, glob, unicodedata, fitz
from difflib import SequenceMatcher
from umum import DASAR
P = os.path.join(DASAR, '04_studi_inti', 'pdf'); T = os.path.join(DASAR, '04_pengodean', 'teks_halaman')
o = pd.read_csv(os.path.join(DASAR, '04_studi_inti', '_pilihan.csv')).set_index('id')
MANUAL = {'C1': 'COCOK (pindaian; judul, penulis, dan DOI dibaca dari gambar halaman 1)'}; n = lambda s: re.sub(r'[^a-z0-9]+', ' ', unicodedata.normalize('NFKD', re.sub(r'<[^>]+>', '', s)).lower()).strip(); B = []
for i, r in o.iterrows():
    f = os.path.join(P, i + '.pdf')
    if not os.path.exists(f): continue
    d = fitz.open(f); h = [p.get_text('text', sort=False) for p in d]; a = n(' '.join(h[:3])); j = n(r.Title)
    kata = j.split(); ada = sum(k in a.split() for k in kata) / len(kata)
    m = SequenceMatcher(None, j, a, autojunk=False).find_longest_match(0, len(j), 0, len(a)).size / len(j)
    doi = str(r.DOI).lower() in ' '.join(h).lower(); kar = [len(x.strip()) for x in h]
    if sum(kar) > 500:                                       # PDF pindaian: teks dari pengenalan huruf dibiarkan
      with open(os.path.join(T, i + '.txt'), 'w') as g:
        for k, x in enumerate(h, 1): g.write(f'===== HALAMAN PDF {k} =====\n{x.strip()}\n\n')
    B.append(dict(id=i, halaman=len(h), kata_judul=round(ada, 2), judul_runtut=round(m, 2), doi_di_pdf=doi, halaman_tanpa_teks=sum(c < 100 for c in kar), status=MANUAL.get(i) or ('COCOK' if ada >= .9 and (m >= .5 or doi) else 'PERIKSA'), judul=r.Title))
b = pd.DataFrame(B); b.to_csv(os.path.join(DASAR, '04_studi_inti', 'cek_judul_pdf.csv'), index=False); print(b.drop(columns='judul').to_string())
