"""M3: M2 + periode lima tahun dokumen dikutip (menahan jeda sitasi). Ditambahkan sesudah uji utama. Juga klaster halus (deskriptif)."""
from importlib import import_module
u = import_module('02_jaringan_sitasi'); from umum import *
from concurrent.futures import ProcessPoolExecutor
if __name__ == '__main__':
    d = muat(); e, _ = tautan(d); d['s3'] = d.matriks + '_' + ((d.th - 2000) // 5).astype(str); tg = {}
    for a, b in (('A', 'B'), ('A', 'OCC'), ('A', 'REM'), ('REM', 'B'), ('OCC', 'B'), ('OCC', 'REM')): tg[f'M3_{a}_{b}'] = (d, e, dict(A=a, B=b, stratum='s3'))
    aq = d[d.matriks == 'AQ'].reset_index(drop=True); la = d[d.matriks == 'LA'].reset_index(drop=True)
    tg['M3_A_B_akuakultur'] = (aq, tautan(aq)[0], dict(stratum='s3')); tg['M3_A_B_tanah'] = (la, tautan(la)[0], dict(stratum='s3'))
    tg['M2_seed_lain'] = (d, e, dict(stratum='matriks', seed=SEED + 1))
    k = pd.read_csv(os.path.join(H, 'dokumen_klaster.csv'), dtype=str).set_index('EID').klaster_bc; d['kl'] = d.EID.map(k).values; u_ = [str(i) for i in range(1, 7)]
    for i, a in enumerate(u_):
        for b in u_[i + 1:]: tg[f'klaster_{a}_{b}'] = (d, e, dict(kol='kl', A=a, B=b))
    br = []
    with ProcessPoolExecutor(8) as px:
        fu = {n: px.submit(u.uji, *v[:2], **v[2]) for n, v in tg.items()}
        for n, f in fu.items(): br += [dict(analisis=n, **x) for x in f.result()[0]]
    r = pd.DataFrame(br); r.to_csv(os.path.join(H, 'uji_sitasi_tambahan.csv'), index=False); print(r[(r.arah == 'A<->B') | (r.analisis.str.startswith('M3_A_B') & (r.arah.isin(['A->B', 'B->A'])))].to_string())
    g = dict(zip(d.EID, d.trad)); j = d.set_index('EID'); ab = [(a, b) for a, b in e if {g[a], g[b]} == {'A', 'B'}]
    q = pd.DataFrame([{'EID_pengutip': a, 'EID_dikutip': b, 'arah': g[a] + '->' + g[b], 'th': j.th[a], 'tipe_pengutip': j['Document Type'][a], 'pengutip': j.Title[a], 'dikutip': j.Title[b]} for a, b in ab]); q.to_csv(os.path.join(H, 'tautan_jembatan_A_B.csv'), index=False)
    print(len(q), q.tipe_pengutip.value_counts().to_dict(), 'pengutip unik', q.EID_pengutip.nunique()); print(q.groupby('arah').pengutip.value_counts().groupby(level=0).head(5)); print(q.groupby('arah').dikutip.value_counts().groupby(level=0).head(5))
