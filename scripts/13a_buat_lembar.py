import csv, os, json, pandas as pd
from umum import DASAR
Q = os.path.join(DASAR, '04_pengodean'); o = pd.read_csv(os.path.join(DASAR, '04_studi_inti', '_pilihan.csv'))
yt = ['ya', 'tidak']; N = {'S1': ['metode', 'keberadaan', 'penghilangan', 'resistansi', 'serapan_nasib']}
for k, m in zip('abcdefg', ['ikan', 'udang_kerang', 'air', 'sedimen', 'tanah', 'pupuk', 'tanaman']): N[f'S2{k}_{m}'] = yt
N |= {'S3': ['LC_MSMS', 'LC_lain', 'GC', 'uji_imun', 'sensor_spektroskopi', 'tidak_diukur'], 'S4': ['LOQ', 'LOD_saja', 'CC_saja', 'di_suplemen', 'tidak_ada'],
      'S5': ['S_N', 'simpangan_blangko_kurva', 'kadar_terendah_teruji', 'lain', 'tidak_dijelaskan', 'TB'], 'S6': yt + ['TB'], 'S7': yt + ['TB']}
for k, m in zip('abcd', ['pangan', 'ekotoks', 'seleksi', 'pemicu_tanah']): N[f'S8{k}_{m}'] = yt
N |= {'S9': ['Codex', 'UE', 'AS', 'Tiongkok', 'nasional_lain', 'lebih_dari_satu', 'tidak_ada'], 'S10': ['persen_atau_waktu_paruh', 'di_bawah_batas_ukur', 'batas_hukum', 'ambang_ekotoksik', 'ambang_seleksi', 'TB'],
      'S11': ['tidak', 'gen', 'fenotipe', 'keduanya'], 'S12': ['aman_atau_patuh', 'terbatas_oleh_metode', 'tanpa_tafsiran', 'tidak_ada_hasil_demikian'], 'S13': ['positif', 'tidak_ada_atau_campuran', 'tidak_diuji', 'TB'], 'S14': yt}
json.dump(N, open(os.path.join(Q, 'nilai_diizinkan.json'), 'w'), indent=1)
kol = ['id', 'judul'] + [x for k in N for x in (k, k + '_kutipan', k + '_lokasi')] + ['yakin', 'catatan']
V = ['id', 'no', 'senyawa', 'golongan', 'matriks', 'besaran', 'nilai_min', 'nilai_maks', 'satuan', 'basis', 'halaman', 'lokasi', 'kutipan', 'yakin', 'catatan']
for c in ('coder1', 'coder2'):
    f = os.path.join(Q, c); os.makedirs(f, exist_ok=True)
    for n, kk, b in (('lembar_studi.csv', kol, [[r.id, r.Title] + [''] * (len(kol) - 2) for r in o.itertuples()]), ('lembar_nilai.csv', V, [])):
        if not os.path.exists(os.path.join(f, n)): w = csv.writer(open(os.path.join(f, n), 'w', newline='')); w.writerow(kk); w.writerows(b)
print(len(N), 'kode tertutup;', len(kol), 'kolom')
