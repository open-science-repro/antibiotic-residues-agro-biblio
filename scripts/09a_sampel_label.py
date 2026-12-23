"""Sampel berstrata 240 dokumen untuk validasi label tradisi. Kunci dan bobot ditulis di luar folder pengode."""
from umum import *
O = os.path.join(DASAR, '03_analisis', 'pengode_label_AB'); Q = os.path.join(DASAR, '03_analisis', 'kunci_label_AB')
ALOK = {('A','AQ'):42, ('A','LA'):30, ('A','CAMPUR'):3, ('AB','AQ'):4, ('AB','LA'):4,
        ('B','AQ'):28, ('B','LA'):42, ('B','CAMPUR'):5, ('OCC','AQ'):26, ('OCC','LA'):22, ('OCC','CAMPUR'):4,
        ('REM','AQ'):12, ('REM','LA'):16, ('REM','CAMPUR'):2}
assert sum(ALOK.values()) == 240 and not os.path.exists(os.path.join(O, 'lembar_sampel.csv'))
d = muat(); b = []
for k, ((t, m), n) in enumerate(ALOK.items()):
    s = d[(d.trad == t) & (d.matriks == m)].sort_values('EID')
    x = s.sample(n, random_state=SEED + k).copy(); x['N_strata'], x['n_strata'], x['bobot'] = len(s), n, len(s) / n; b.append(x)
s = pd.concat(b).sample(frac=1, random_state=7113).reset_index(drop=True)
s['id'] = [f'L{i:03d}' for i in range(1, 241)]
assert abs(s.bobot.sum() - len(d)) < 1e-6 and s.EID.is_unique
pub = s[['id', 'Title', 'abstrak', 'Author Keywords']].copy(); pub.columns = ['id', 'Title', 'Abstract', 'Keywords']
for c in ('label', 'yakin', 'alasan'): pub[c] = ''
pub.to_csv(os.path.join(O, 'lembar_sampel.csv'), index=False)
s[['id', 'EID', 'DOI', 'Year', 'trad', 'matriks', 'B1', 'N_strata', 'n_strata', 'bobot']].to_csv(os.path.join(Q, 'kunci_sampel.csv'), index=False)
s.groupby(['trad', 'matriks'])[['N_strata', 'n_strata', 'bobot']].first().to_csv(os.path.join(Q, 'bobot_strata.csv'))
print(s.groupby(['trad', 'matriks']).n_strata.first()); print('abstrak kosong', (pub.Abstract.str.len() < 50).sum(), 'kata kunci kosong', (pub.Keywords == '').sum())
