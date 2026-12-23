"""Uji tambahan sesudah hasil utama: (a) istilah kepekaan masuk B; (b) B dipecah menjadi resistansi saja dan resistansi + antibiotik."""
from importlib import import_module
u = import_module('02_jaringan_sitasi'); from umum import *
from concurrent.futures import ProcessPoolExecutor
if __name__ == '__main__':
    d = muat(); e, _ = tautan(d); lama = set(pd.read_csv(os.path.join(K, '_versi_1621_20261211', 'korpus_final.csv'), dtype=str).EID)
    print('tradisi 74 rekaman baru', d[~d.EID.isin(lama)].trad.value_counts().to_dict())
    SUS = r'susceptib|sensitivity of|sensitivity pattern|\bmics?\b|inhibitory concentration|antibiogram|resistance (?:to|in|of|among)|resistant|resistance pattern|drug resistance'
    s = d.trad.isin(['OCC', 'REM']) & d.judul_only.str.contains(SUS); print('judul kepekaan di luar B', int(s.sum()), 'baru', int((s & ~d.EID.isin(lama)).sum())); [print('  ', t[:130]) for t in d.Title[s]]
    d['T1'] = d.trad.mask(s, 'B')
    # sebutan antibiotik sebagai zat sesudah membuang frasa resistansi
    x = d.judul_only.str.replace(r'(?:antibiotics?|antimicrobials?|[\w-]+cyclines?|sulfon\w+|quinolones?|multi-?drug|drug)[- ](?:and [\w-]+ )?(?:resist\w+|susceptib\w+)', ' ', regex=True)
    zat = x.str.contains(r'antibiotics?\b|residu\w* (?:of )?(?:antib|veterin)|veterinary (?:drug|antib)|\w+cycline|sulfa\w+|sulfon\w+|\w+floxacin|florfenicol|tylosin|quinolones?|chloramphenicol|macrolide|amoxicillin|ceftiofur|pirlimycin')
    d['T2'] = d.trad.mask((d.trad == 'B') & zat, 'B_zat'); print(d.T2.value_counts().to_dict())
    for g in ('B', 'B_zat'): print(g); [print('  ', t[:120]) for t in d[d.T2 == g].Title.sample(10, random_state=1)]
    tg = {}
    for mm, st in (('M1', None), ('M2', 'matriks')):
        tg[('kepekaan_masuk_B', mm)] = dict(kol='T1', stratum=st); tg[('B_resistansi_saja', mm)] = dict(kol='T2', stratum=st); tg[('B_resistansi+antibiotik', mm)] = dict(kol='T2', B='B_zat', stratum=st)
    br = []
    with ProcessPoolExecutor(6) as px:
        for k, f in {k: px.submit(u.uji, d, e, **v) for k, v in tg.items()}.items(): br += [dict(analisis=k[0], model=k[1], **z) for z in f.result()[0][:3]]
    r = pd.DataFrame(br); r.to_csv(os.path.join(H, 'uji_sitasi_posthoc.csv'), index=False); print(r.to_string())
