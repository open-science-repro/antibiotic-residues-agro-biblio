"""Terapkan 04_studi_inti/aturan_pemilihan.md: kombinasi berskor jumlah tertinggi yang memenuhi batas golongan waktu."""
import pandas as pd, os, itertools
from umum import DASAR
F = os.path.join(DASAR, '04_studi_inti'); c = pd.read_csv(os.path.join(F, 'calon_per_slot.csv'))
TAK = {'2-s2.0-85010378007': 'tinjauan (tertulis di judul)', '2-s2.0-85163531421': 'sintesis 134 publikasi, tanpa data primer',
       '2-s2.0-84862806791': 'kadar antibiotik tidak diukur', '2-s2.0-85034053327': 'kadar antibiotik tidak diukur',
       '2-s2.0-84884239313': 'kadar antibiotik tidak diukur', '2-s2.0-26444496142': 'abstrak tidak melaporkan kadar antibiotik terukur'}
GOL = ['2000-09', '2010-17', '2018-26']; c['p1'] = c.Authors.str.split(';').str[0].str.strip()
jl = c[c.slot == 'P'].copy()
for q in range(4): c = pd.concat([c, jl[(jl.urut_jalur - 1) // 7 == q].assign(slot=f'P_q{q+1}')])
SL = {'J': ['J_AQ_A', 'J_AQ_B', 'J_LA_A', 'J_LA_B'], 'P': [f'P_q{i}' for i in (1, 2, 3, 4)], 'DT': ['DT_tanah', 'DT_pupuk', 'DT_tanaman'], 'DA': ['DA_ikan', 'DA_ikan', 'DA_udang', 'DA_air'],
      'R': ['R_AQ', 'R_tanaman'], 'H': ['H_AQ', 'H_AQ', 'H_LA', 'H_LA'], 'S': ['S_AQ', 'S_AQ', 'S_LA', 'S_LA']}
pakai, pen, out, log = {}, {}, [], []
for s, kum in SL.items():
    cal = []
    for k in kum:                                                         # cukup 4 calon teratas tiap golongan
        x = c[(c.slot == k) & ~c.EID.isin(TAK) & ~c.EID.isin(pakai)].copy(); x['nilai'] = x.nAB if s == 'J' else x.skor
        x = x.sort_values(['nilai', 'skor', 'EID'], ascending=[False, False, True]); cal.append(x.groupby('gol', sort=False).head(4))
    best = None
    for kb in itertools.product(*[list(x.itertuples()) for x in cal]):
        E = [r.EID for r in kb]; g = [r.gol for r in kb]; p = [r.p1 for r in kb]
        if len(set(E)) < len(E) or any(p.count(a) + pen.get(a, 0) > 2 for a in p): continue
        maks = 2 if len(kb) == 4 else 1
        if any(g.count(a) > maks for a in g) or len(set(g)) < min(3, len(kb)): continue
        v = (round(sum(r.nilai for r in kb), 4), round(sum(r.skor for r in kb), 4), [-ord(z) for z in ''.join(sorted(E))])
        if best is None or v > best[0]: best = (v, kb)
    for k, r in zip(kum, best[1]): pakai[r.EID] = s; pen[r.p1] = pen.get(r.p1, 0) + 1; out.append((s, k, r))
    for k in dict.fromkeys(kum):
        x = c[c.slot == k].sort_values('peringkat'); ba = x[x.EID.isin([r.EID for z, kk, r in out if kk == k])].peringkat.max()
        for r in x[x.peringkat <= ba].itertuples():
            ket = 'DIPILIH' if any(r.EID == q.EID and kk == k for z, kk, q in out) else 'tidak layak: ' + TAK[r.EID] if r.EID in TAK else 'mengisi slot ' + pakai[r.EID] if r.EID in pakai else 'batas golongan waktu atau penulis pertama'
            log.append((s, k, r.peringkat, r.EID, r.th, r.skor, ket, r.Title))
cad = []
for s in ('DA', 'DT', 'H', 'S', 'R'):
    for r in c[c.slot.isin(SL[s])].sort_values(['skor', 'EID'], ascending=[False, True]).drop_duplicates('EID').itertuples():
        ket = 'mengisi slot ' + pakai[r.EID] if r.EID in pakai else 'tidak layak: ' + TAK[r.EID] if r.EID in TAK else 'penulis pertama sudah dua kali' if pen.get(r.p1, 0) >= 2 else 'CADANGAN'
        log.append((s, 'cadangan', r.peringkat, r.EID, r.th, r.skor, ket, r.Title))
        if ket == 'CADANGAN': pakai[r.EID] = 'cadangan'; pen[r.p1] = pen.get(r.p1, 0) + 1; cad.append((s, r.slot, r)); break
out.sort(key=lambda z: ['P', 'J', 'DA', 'DT', 'R', 'H', 'S'].index(z[0]))
B = [dict(id=f'K{i+1:02d}' if i < 25 else f'C{i-24}', status='inti' if i < 25 else 'cadangan', slot=s, kumpulan=k, **{n: getattr(r, n) for n in ('peringkat', 'EID', 'DOI', 'th', 'gol', 'trad', 'matriks', 'klaster', 'skor', 'lok', 'cit', 'nAB', 'urut_jalur', 'Title', 'Authors')}) for i, (s, k, r) in enumerate(out + cad)]
o = pd.DataFrame(B); o.to_csv(os.path.join(F, '_pilihan.csv'), index=False)
pd.DataFrame(log, columns=['slot', 'kumpulan', 'peringkat', 'EID', 'tahun', 'skor', 'keputusan', 'judul']).to_csv(os.path.join(F, 'log_pemilihan.csv'), index=False)
o['T'] = o.Title.str[:75]; print(o[['id', 'slot', 'kumpulan', 'peringkat', 'th', 'trad', 'skor', 'nAB', 'DOI', 'T']].to_string()); print(o[o.status == 'inti'].groupby(['trad', 'matriks']).size(), o.gol.value_counts())
