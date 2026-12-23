"""Ringkasan RQ3 dari lembar final dan keluaran pembanding. Semua angka RQ3 di naskah dibaca dari hasil/rq3.json."""
from umum import *
Q = os.path.join(DASAR, '04_pengodean'); rb = lambda p: pd.read_csv(os.path.join(Q, p), dtype=str, keep_default_na=False)
S = rb('ajudikasi/final_lembar_studi.csv').set_index('id'); V = rb('ajudikasi/final_lembar_nilai.csv'); th = pd.read_csv(os.path.join(DASAR, '04_studi_inti', 'daftar_studi_inti.csv'), dtype=str).set_index('id').th.astype(int)
A = rb('banding/banding_25_studi.csv'); X = rb('banding/banding_suplemen.csv'); U = ['UE MRL', 'UE RPA', 'PNECres WHO']; R = {}
def lap(b):
    b = b[b.senyawa != 'rentang_semua']; c = b[b.pembanding.isin(U)].copy(); c['lo'] = c.rasio_min.astype(float); c['hi'] = c.rasio_maks.astype(float); c['med'] = pd.to_numeric(c.C_Kd_median) / c.nilai_pembanding.astype(float)
    c['kel'] = c.matriks.map({'ikan': 'tissue', 'udang_kerang': 'tissue', 'air': 'water', 'tanah': 'soil', 'pupuk_kompos': 'manure'})
    t = {'n': len(c), 'studi': c.id.nunique(), 'id': sorted(c.id.unique())}
    for k, g in c.groupby('kel'): t[k] = {'n': len(g), 'studi': sorted(g.id.unique()), **g.kelas.value_counts().to_dict(), 'rasio_maks': [g.hi.min(), g.hi.max()]}
    x = b[b.kelas == 'tidak_dapat_dibandingkan']; t['tak_banding'] = {'n': len(x), 'matriks': x.matriks.value_counts().to_dict(), 'alasan': x.alasan.value_counts().to_dict()}
    m = c[c.kel == 'soil']; t['tanah_median'] = {'n': int(m.med.notna().sum()), 'di_bawah': int((m.med <= 1).sum()), 'di_atas': [f'{r.id} {r.senyawa} {r.med:.2f}' for r in m.itertuples() if r.med > 1]}
    return t, c
R['utama'], CA = lap(A); R['suplemen'], CX = lap(X)
for k in [c for c in S if not c.endswith(('_kutipan', '_lokasi')) and c != 'judul']: R[k] = {v: sorted(S.index[S[k] == v]) for v in sorted(set(S[k]))}
R['uji_penghilangan'] = sorted(S.index[S.S10 != 'TB']); R['pn_seleksi_dari_2016'] = [i for i in S.index if th[i] >= 2016]; R['dari_2012'] = [i for i in S.index if th[i] >= 2012]
pn = rb('acuan_RQ3/pnec_msc.csv').set_index('senyawa'); kd = rb('acuan_RQ3/kd.csv'); f = lambda s: float(s) if s else None
R['target'] = {s: {'air': f(pn.pnec_res_ugL[s]), **{k: (f(pn.pnec_res_ugL[s]) * float(z[c]) if z[c] else None) for k, c in (('tanah_min', 'kd_min_Lkg'), ('tanah_median', 'kd_median_Lkg'))}} for s in pn.index if f(pn.pnec_res_ugL[s]) for z in [dict(next((r._asdict() for r in kd.itertuples(index=False) if r.senyawa == s and r.matriks == 'tanah'), {'kd_min_Lkg': '', 'kd_median_Lkg': ''}))]}
w = pd.concat([CA.assign(l='utama'), CX.assign(l='suplemen')]); w = w[w.kel == 'water']; R['kepekaan'] = {}
for nm, kol in (('murray_min', 'murray_min_ugL'), ('murray_median', 'murray_median_ugL'), ('msc_min', 'msc_gullberg_min_ugL')):
    L = [(r.id, r.senyawa, r.l, float(r.batas_maks) / float(pn[kol][r.senyawa])) for r in w.itertuples() if pn[kol][r.senyawa]]
    R['kepekaan'][nm] = {'n': len(L), 'tak_terjangkau': [f'{a} {b} {c} {d:.3g}' for a, b, c, d in L if d > 1], 'terjangkau': [f'{a} {b} {c} {d:.3g}' for a, b, c, d in L if d <= 1]}
k = rb('kesepakatan.csv'); R['kappa'] = [float(k.kappa.replace('', np.nan).astype(float).min()), float(k.kappa.replace('', np.nan).astype(float).max())]; R['setuju_studi'] = [int(round((k.sepakat.astype(float) * k.n.astype(int)).sum())), int(k.n.astype(int).sum())]
z = rb('kesepakatan_nilai.csv').set_index('kelompok'); R['setuju_nilai'] = {i: [int(z.sama[i]), int(z.baris[i])] for i in z.index}
R['pemicu_100'] = {r.senyawa: {k: (100 / float(getattr(r, c)) / f(pn.pnec_res_ugL[r.senyawa]) if getattr(r, c) else None) for k, c in (('Kd_min', 'kd_min_Lkg'), ('Kd_median', 'kd_median_Lkg'), ('Kd_maks', 'kd_maks_Lkg'))} for r in kd.itertuples() if r.matriks == 'tanah' and f(pn.pnec_res_ugL[r.senyawa])}
ada = S.index[~S.S4.isin(['di_suplemen', 'tidak_ada'])]; R['batas_di_teks'] = list(ada); R['batas_di_teks_2016'] = [i for i in ada if th[i] >= 2016]; R['tahun'] = {i: int(th[i]) for i in S.index}
pd.concat([CA.assign(lapisan='utama'), CX.assign(lapisan='suplemen')])[['lapisan', 'id', 'senyawa', 'kel', 'matriks', 'besaran', 'batas_maks', 'satuan_baku', 'pembanding', 'nilai_pembanding', 'lo', 'med', 'hi', 'kelas', 'tanda']].to_csv(os.path.join(H, 'rq3_perbandingan.csv'), index=False)
json.dump(R, open(os.path.join(H, 'rq3.json'), 'w'), indent=1, ensure_ascii=False, default=float); print(json.dumps({k: R[k] for k in ('pemicu_100', 'batas_di_teks', 'batas_di_teks_2016', 'target')}, default=float))
