"""Perbandingan batas ukur studi inti dengan batas pangan dan ambang seleksi (RQ3).
Pakai: python 14_banding_RQ3.py <lembar_nilai_final.csv> <keluaran.csv> [--jenis-pupuk berkas.csv]
Berkas jenis pupuk berkolom id,jenis,kutipan,pembeda (pupuk_kandang, kompos, lumpur, digestat, campuran); pembeda = teks di kolom lokasi bila satu studi memisahkan beberapa bahan.
Aturan: 04_pengodean/acuan_RQ3/KUNCI_ACUAN.md. Skrip berhenti bila sidik nilai acuan berubah."""
import argparse, csv, hashlib, re, sys, unicodedata
from pathlib import Path
A = Path(__file__).resolve().parents[2] / '04_pengodean' / 'acuan_RQ3'
ap = argparse.ArgumentParser(); ap.add_argument('masuk'); ap.add_argument('keluar'); ap.add_argument('--jenis-pupuk')
o = ap.parse_args()
if re.search(r'coder\d', str(Path(o.masuk).resolve())): sys.exit('Berhenti: pakai lembar final hasil ajudikasi, bukan isian pengode.')
for b in (A/'sidik_kunci.txt').read_text().splitlines():
    m = re.match(r'([0-9a-f]{64})  (\S+)$', b)
    if m and hashlib.sha256((A/m[2]).read_bytes()).hexdigest() != m[1] and m[2].endswith('.csv'):
        sys.exit(f'Berhenti: {m[2]} berbeda dari versi terkunci.')
baca = lambda p: list(csv.DictReader(open(p, encoding='utf-8-sig', newline='')))
P = {r['senyawa']: r for r in baca(A/'pnec_msc.csv')}; M = {r['senyawa']: r for r in baca(A/'mrl.csv')}
K = {(r['senyawa'], r['matriks']): r for r in baca(A/'kd.csv')}
JP = baca(o.jenis_pupuk) if o.jenis_pupuk else []
def jenis(r): return next((x['jenis'] for x in JP if x['id'] == r['id'] and (x.get('pembeda') or '') in r['lokasi']), 'belum diisi')
f = lambda s: float(s) if s not in ('', None) else None
PADAT = {'ng/g':1,'ug/kg':1,'ppb':1,'mg/kg':1e3,'ug/g':1e3,'ppm':1e3,'ng/kg':1e-3,'pg/g':1e-3}
CAIR = {'ug/l':1,'ng/ml':1,'ppb':1,'ng/l':1e-3,'pg/ml':1e-3,'ppt':1e-3,'mg/l':1e3,'ug/ml':1e3,'ppm':1e3}
MOL = {'m':1e6,'mm':1e3,'um':1,'nm':1e-3,'pm':1e-6}
def satuan(s):
    s = unicodedata.normalize('NFKC', s).replace('μ','u').replace('µ','u').replace('−','-').strip()
    s = re.sub(r'\s*(kg|g|L|l|mL|ml)-1$', r'/\1', s).replace(' ','')
    return 'M' if s == 'M' else s
def ubah(v, s, cair, mm):
    u = satuan(s)
    if cair:
        if re.fullmatch(r'(m|u|n|p)?(M|mol/L|mol/l)', u):
            k = re.sub(r'(M|mol/[Ll])$', '', u) + 'm'
            return v * MOL[k] * mm
        return v * CAIR[u.lower()]
    return v * PADAT[u.lower()]
def angka(s):
    s = unicodedata.normalize('NFKC', s).strip().replace('−', '-'); q = re.fullmatch(r'([0-9.]+) ?[×x] ?10\^?(-?\d+)', s)
    if q: return float(q[1]) * 10 ** int(q[2])
    if ',' in s or not re.fullmatch(r'[0-9.]+(?:[eE][+-]?\d+)?', s): raise ValueError(s)
    return float(s)
B = [r for r in baca(o.masuk) if r['besaran'] in ('LOD','LOQ')]
ins = lambda r: 'instrumen' in r['catatan'].lower()
ada = {(r['id'], r['senyawa'], r['matriks']) for r in B if r['besaran'] == 'LOQ' and not ins(r)}
KOL = 'id no senyawa matriks besaran nilai_min nilai_maks satuan basis tanda batas_min batas_maks satuan_baku pembanding nilai_pembanding C_Kd_min C_Kd_median C_Kd_maks rasio_min rasio_maks rasio_kepekaan kelas alasan'.split()
H = []
def tulis(r, **k): H.append({**{c: r.get(c, '') for c in KOL}, **k})
g = lambda x: '' if x is None else f'{x:.4g}'
for r in B:
    s, m, t = r['senyawa'], r['matriks'], []
    td = lambda a: tulis(r, tanda='; '.join(t), kelas='tidak_dapat_dibandingkan', alasan=a)
    if s == 'rentang_semua': td('baris rentang gabungan'); continue
    if s not in P: td('senyawa di luar daftar penunjuk'); continue
    if ins(r): td('batas instrumen, belum mencakup matriks'); continue
    if r['besaran'] == 'LOD':
        if (r['id'], s, m) in ada: continue
        t.append('LOD, LOQ tidak dilaporkan')
    if m != 'air' and re.fullmatch(r'[munp]?M', satuan(r['satuan'])): td('batas molar pada usap permukaan, bukan kadar per bobot jaringan'); continue
    try: lo, hi = sorted(ubah(angka(r[c]), r['satuan'], m == 'air', f(P[s]['massa_molar'])) for c in ('nilai_min','nilai_maks'))
    except (ValueError, KeyError) as e: tulis(r, kelas='periksa_manual', alasan=f'nilai atau satuan tidak terbaca: {e}'); continue
    u = 'µg/L' if m == 'air' else 'µg/kg'; d = dict(batas_min=g(lo), batas_maks=g(hi), satuan_baku=u)
    pn = f(P[s]['pnec_res_ugL'])
    if m in ('ikan','udang_kerang'):
        if r['basis'] == 'bobot_kering': td('bobot kering, batas pangan berlaku pada bobot segar'); continue
        if r['basis'] != 'bobot_basah': t.append('basis tidak dinyatakan, dianggap bobot segar')
        x = M[s]; pasangan = [(f"UE {x['jenis']}", f(x[f'{m}_ugkg'])), ('Codex MRL', f(x['codex_ikan_ugkg' if m == 'ikan' else 'codex_udang_ugkg']))]
        if pasangan[0][1] is None: td('tidak tercantum dalam (EU) 37/2010')
        for n, v in pasangan:
            if v: tulis(r, **d, tanda='; '.join(t), pembanding=n, nilai_pembanding=g(v), rasio_min=g(lo/v), rasio_maks=g(hi/v), kelas='terjangkau' if hi <= v else 'tidak_terjangkau')
    elif m == 'tanaman': td('tidak ada MRL antibiotik untuk tanaman dalam acuan')
    elif pn is None: td('tidak ada PNECres dalam WHO 2024')
    elif m == 'air':
        q = P[s]; kep = [f'{n} {g(hi/f(q[c]))}' for n, c in (('MSC terkecil','msc_gullberg_min_ugL'),('MSC terbesar','msc_gullberg_maks_ugL'),('Murray terkecil','murray_min_ugL'),('Murray median','murray_median_ugL'),('Murray terbesar','murray_maks_ugL')) if q[c]]
        tulis(r, **d, tanda='; '.join(t), pembanding='PNECres WHO', nilai_pembanding=g(pn), rasio_min=g(lo/pn), rasio_maks=g(hi/pn), rasio_kepekaan='; '.join(kep), kelas='terjangkau' if hi <= pn else 'tidak_terjangkau')
    else:
        if r['basis'] == 'bobot_basah': td('bobot basah, Kd berlaku pada bobot kering'); continue
        if m == 'pupuk_kompos' and jenis(r) != 'pupuk_kandang': td(f"jenis bahan {jenis(r)}, Kd hanya untuk pupuk kandang"); continue
        k = K.get((s, m))
        if not k: td('tidak ada Kd bersumber untuk senyawa dan matriks ini'); continue
        if r['basis'] != 'bobot_kering': t.append('basis tidak dinyatakan, dianggap bobot kering')
        a, md, z = f(k['kd_min_Lkg']), f(k['kd_median_Lkg']), f(k['kd_maks_Lkg']); buka = k['maks_terbuka'] == 'ya'
        if buka: t.append('Kd terbesar tidak terbatas')
        atas = hi / a; bawah = hi / z if z else None
        kelas = 'terjangkau' if atas <= pn else 'tidak_terjangkau' if bawah and bawah > pn and not buka else 'bergantung_Kd'
        tulis(r, **d, tanda='; '.join(t), pembanding='PNECres WHO', nilai_pembanding=g(pn), C_Kd_min=g(atas), C_Kd_median=g(hi/md if md else None), C_Kd_maks=g(bawah), rasio_min=g(bawah/pn if bawah else None), rasio_maks=g(atas/pn), kelas=kelas)
with open(o.keluar, 'w', encoding='utf-8', newline='') as h:
    w = csv.DictWriter(h, KOL); w.writeheader(); w.writerows(H)
from collections import Counter
print(len(B), 'baris batas;', len(H), 'baris hasil;', dict(Counter(x['kelas'] for x in H)))
