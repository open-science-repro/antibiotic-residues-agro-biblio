"""Kesepakatan baris nilai dua pengode sebelum ajudikasi. Baris dipadankan menurut studi, senyawa, matriks, dan besaran.
Aturan notasi: huruf besar/kecil, spasi, mu (U+00B5/U+03BC), tanda minus, koma ribuan, 'x'/'×', serta nd/n.d./ND/not detected dianggap sama; angka dibandingkan sebagai bilangan."""
from umum import *
import csv, unicodedata, sys
from collections import defaultdict
Q = os.path.join(DASAR, '04_pengodean')
def nm(s):
    s = unicodedata.normalize('NFKC', s).lower().replace('μ', 'µ').replace('−', '-').replace('–', '-').replace('×', 'x').replace(',', '').strip()
    s = re.sub(r'\s+', '', s); s = {'n.d.': 'nd', 'notdetected': 'nd', 'n.d': 'nd', 'approximately': ''}.get(s, s)
    m = re.fullmatch(r'([\d.]+)x10\^?(-?\d+)', s)
    if m: return f'{float(m[1])*10**int(m[2]):.6g}'
    try: return f'{float(s):.6g}'
    except ValueError: return s
def sat(s): s = re.sub(r'(kg|g|l|ml)-1$', r'/\1', nm(s)); return {'days': 'd', 'day': 'd', 'hari': 'd'}.get(s, s).replace('ofsample', '')
D = {}
def baca(c, f):
    D[c] = defaultdict(list)
    for r in csv.DictReader(open(os.path.join(Q, c, f), encoding='utf-8-sig')): D[c][(r['id'], r['senyawa'].strip().lower(), r['matriks'], r['besaran'])].append((nm(r['nilai_min']), nm(r['nilai_maks']), sat(r['satuan'])))
for c in ('coder1', 'coder2'): baca(c, 'lembar_nilai.csv')
def hitung(sub):
    tot = sama = satu = 0; beda = []
    for k in sorted(set(D['coder1']) | set(D['coder2'])):
        if not sub(k): continue
        a, b = list(D['coder1'].get(k, [])), list(D['coder2'].get(k, []))
        for x in a[:]:
            if x in b: a.remove(x); b.remove(x); tot += 1; sama += 1
        tot += max(len(a), len(b)); satu += abs(len(a) - len(b))
        if a or b: beda.append((k, a, b))
    return tot, sama, satu, beda
H_ = []
for n, f in (('semua', lambda k: True), ('batas ukur, semua baris', lambda k: k[3] in ('LOD', 'LOQ')), ('batas ukur, senyawa penunjuk', lambda k: k[3] in ('LOD', 'LOQ') and k[1] != 'rentang_semua'), ('lainnya', lambda k: k[3] not in ('LOD', 'LOQ'))):
    t, s, u, bd = hitung(f); H_.append((n, t, s, round(100*s/t, 1), u, t - s - u))
for c in ('coder1', 'coder2'): baca(c, 'lembar_suplemen.csv')
t, s, u, bd = hitung(lambda k: k[0] in ('K08', 'K09', 'K18', 'K19')); H_.append(('suplemen, empat studi terpakai', t, s, round(100*s/t, 1), u, t - s - u)); print(bd)
for c in ('coder1', 'coder2'): baca(c, 'lembar_nilai.csv')
R = pd.DataFrame(H_, columns=['kelompok', 'baris', 'sama', 'persen', 'hanya_satu_pengode', 'nilai_berbeda']); R.to_csv(os.path.join(Q, 'kesepakatan_nilai.csv'), index=False); print(R.to_string())
if '-v' in sys.argv: [print(x) for x in hitung(lambda k: True)[3] if x[1] and x[2]]
