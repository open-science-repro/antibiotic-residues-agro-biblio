"""Gabungkan pilihan, akses, dan cek PDF menjadi daftar studi inti dan daftar tertutup."""
import pandas as pd, os
from umum import DASAR, muat
F = os.path.join(DASAR, '04_studi_inti'); o = pd.read_csv(os.path.join(F, '_pilihan.csv')); a = pd.read_json(os.path.join(F, '_akses.json')); o = o.merge(a, on='id')
J = dict(zip(muat().EID, muat()['Source title'])); o['jurnal'] = o.EID.map(J)
kun = {'P_q1': 'kuartil 1', 'P_q2': 'kuartil 2', 'P_q3': 'kuartil 3', 'P_q4': 'kuartil 4'}
def dasar(r):
    s = f'skor {r.skor:.3f} (sitasi lokal {int(r.lok)}, Scopus {int(r.cit)})'
    if r.slot == 'P': return f'Jalur utama, simpul {int(r.urut_jalur)}, {kun[r.kumpulan]}; {s}'
    if r.slot == 'J': return f'Penghubung, {int(r.nAB)} tautan A-B, terbanyak di kumpulan {r.kumpulan[2:]}; {s}'
    return f"{ {'DA': 'Deteksi akuakultur', 'DT': 'Deteksi tanah/tanaman', 'R': 'Batas residu', 'H': 'Penghilangan', 'S': 'Seleksi dan gen resistansi'}[r.slot]}, {r.kumpulan.split('_')[1]}, peringkat {r.peringkat}; {s}" + (f'; simpul jalur utama {int(r.urut_jalur)}' if r.urut_jalur == r.urut_jalur else '') + (f'; {int(r.nAB)} tautan A-B' if r.nAB else '')
o['dasar_pemilihan'] = o.apply(dasar, axis=1)
BID = dict(zip(o.id, ['deteksi;tanah/tanaman', 'tanah/tanaman', 'tanah/tanaman', 'resistansi;penghilangan;tanah/tanaman', 'deteksi;akuakultur;batas residu', 'akuakultur;resistansi;batas residu', 'deteksi;tanah/tanaman', 'tanah/tanaman;resistansi',
  'deteksi;akuakultur;batas residu', 'deteksi;akuakultur;batas residu', 'deteksi;akuakultur', 'deteksi;akuakultur;penghilangan;batas residu', 'deteksi;tanah/tanaman', 'deteksi;tanah/tanaman', 'deteksi;tanah/tanaman', 'akuakultur;batas residu', 'tanah/tanaman;batas residu',
  'penghilangan;akuakultur', 'penghilangan;akuakultur', 'penghilangan;tanah/tanaman', 'penghilangan;tanah/tanaman', 'resistansi;akuakultur', 'resistansi;akuakultur', 'resistansi;tanah/tanaman', 'resistansi;penghilangan;tanah/tanaman',
  'deteksi;akuakultur;batas residu', 'deteksi;tanah/tanaman', 'penghilangan;tanah/tanaman', 'resistansi;tanah/tanaman', 'tanah/tanaman;batas residu']))
o['bahan_bidang'] = o.id.map(BID)
def jalan(r):
    if os.path.exists(os.path.join(F, 'pdf', r.id + '.pdf')): return 'sudah ada'
    p = r.penerbit
    if 'Wiley' in p: return 'EZproxy Wiley'
    if 'Oxford' in p: return 'EZproxy Oxford'
    if 'Springer' in p: return 'EZproxy Springer'
    if 'Advancement' in p: return 'akses terbuka; situs penerbit menolak skrip (403), coba EZproxy Taylor & Francis atau peramban'
    if 'American Chemical' in p: return 'ACS, jalur belum diketahui'
    return 'Elsevier akses terbuka (hanya di ScienceDirect)' if r.status_OA in ('gold', 'hybrid') else 'Elsevier tertutup'
o['jalur_teks'] = o.apply(jalan, axis=1)
K = ['id', 'status', 'slot', 'DOI', 'Title', 'Authors', 'th', 'jurnal', 'vol', 'iss', 'hal', 'penerbit', 'status_OA', 'PMCID', 'retraksi', 'trad', 'matriks', 'dasar_pemilihan', 'bahan_bidang', 'jalur_teks', 'EID']
o[K].to_csv(os.path.join(F, 'daftar_studi_inti.csv'), index=False)
t = o[o.jalur_teks != 'sudah ada'][['id', 'DOI', 'penerbit', 'status_OA', 'jalur_teks', 'Title']]; t.to_csv(os.path.join(F, 'daftar_tertutup.csv'), index=False)
print(t.drop(columns='Title').to_string()); i = o[o.status == 'inti']; print(i.bahan_bidang.str.split(';').explode().value_counts()); print((o.Title.str.lower().str[:60] != o.judul_crossref.str.lower().str[:60]).sum(), 'judul beda 60 huruf awal dengan Crossref:', o[o.Title.str.lower().str[:60] != o.judul_crossref.str.lower().str[:60]][['id', 'judul_crossref']].values.tolist())
