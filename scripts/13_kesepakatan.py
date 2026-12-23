"""Periksa lembar dua pengode (nilai sah, kutipan ada di halaman) dan hitung kesepakatan serta kappa Cohen per kode.
Pakai: python 13_kesepakatan.py K05,K15,... [folder_pengodean]"""
import sys, os, re, json, unicodedata, pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
from sklearn.metrics import cohen_kappa_score
from umum import DASAR
I = sys.argv[1].split(','); Q = sys.argv[2] if len(sys.argv) > 2 else os.path.join(DASAR, '04_pengodean'); T = os.path.join(DASAR, '04_pengodean', 'teks_halaman')
N = json.load(open(os.path.join(DASAR, '04_pengodean', 'nilai_diizinkan.json'))); n = lambda s: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', str(s)).lower())
teks = {i: n(open(os.path.join(T, i + '.txt')).read()) if os.path.exists(os.path.join(T, i + '.txt')) else '' for i in I}
L = {c: pd.read_csv(os.path.join(Q, c, 'lembar_studi.csv'), dtype=str).fillna('').set_index('id').loc[I] for c in ('coder1', 'coder2')}; salah = []
for c, d in L.items():
    for i in I:
        for k, v in N.items():
            if d.loc[i, k] not in v: salah.append((c, i, k, 'nilai tidak sah: ' + repr(d.loc[i, k])))
            q = d.loc[i, k + '_kutipan']
            if not q or not d.loc[i, k + '_lokasi']: salah.append((c, i, k, 'kutipan atau lokasi kosong'))
            elif 'TIDAK DITEMUKAN' not in q and not all(n(p) in teks[i] for p in re.split(r'\.\.\.|…', q) if n(p)): salah.append((c, i, k, 'kutipan tidak ada di teks: ' + q[:60]))
pd.DataFrame(salah, columns=['pengode', 'id', 'kode', 'masalah']).to_csv(os.path.join(Q, 'periksa_lembar.csv'), index=False)
R = []
for k in N:
    a, b = L['coder1'][k].values, L['coder2'][k].values; s = (a == b).mean(); kp = cohen_kappa_score(a, b) if len(set(a) | set(b)) > 1 else np.nan
    R.append((k, len(I), round(s, 3), round(kp, 3) if kp == kp else '', 'satu kategori saja' if kp != kp else ''))
R = pd.DataFrame(R, columns=['kode', 'n', 'sepakat', 'kappa', 'catatan']); R.to_csv(os.path.join(Q, 'kesepakatan.csv'), index=False)
semua = [(L['coder1'].loc[i, k], L['coder2'].loc[i, k]) for i in I for k in N]; print(R.to_string()); print('masalah lembar:', len(salah), '| kesepakatan semua kode:', round(np.mean([x == y for x, y in semua]), 3))
