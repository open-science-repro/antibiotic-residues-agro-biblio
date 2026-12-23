"""Peringkat calon studi inti per slot menurut 04_studi_inti/aturan_pemilihan.md."""
from umum import *
d = muat(); k = pd.read_csv(os.path.join(H, 'dokumen_klaster.csv')).set_index('EID')
d['lok'] = d.EID.map(k.sitasi_lokal).astype(float); d['klaster'] = d.EID.map(k.klaster_bc); d['cit'] = pd.to_numeric(d['Cited by'], errors='coerce').fillna(0)
for c in ('lok', 'cit'): d['p_' + c] = [(d.loc[(d.th - t).abs() <= 1, c] < v).mean() + .5 * (d.loc[(d.th - t).abs() <= 1, c] == v).mean() for t, v in zip(d.th, d[c])]
d['skor'] = d[['p_lok', 'p_cit']].mean(axis=1).round(3)
d['gol'] = np.select([d.th <= 2009, d.th <= 2017], ['2000-09', '2010-17'], '2018-26')
e, _ = tautan(d); t = dict(zip(d.EID, d.trad)); n = {}
for a, b in e:
    if {t[a], t[b]} == {'A', 'B'}:
        n[a] = n.get(a, 0) + 1; n[b] = n.get(b, 0) + 1
d['nAB'] = d.EID.map(n).fillna(0).astype(int)
jl = pd.read_csv(os.path.join(H, 'jalur_utama.csv')); jl = jl[(jl.korpus == 'utama') & (jl.jalur == 'global')].EID.tolist()
d['urut_jalur'] = d.EID.map({x: i + 1 for i, x in enumerate(jl)})
ta = (d.Title + ' ' + d['Author Keywords'] + ' ' + d.abstrak).str.lower(); j = d.judul_only; art = d['Document Type'] == 'Article'
kadar = ta.str.contains(r'(?:ng|µg|μg|ug|mg)[ /·]*(?:k?g|l\b|ml)|concentration|residu')
mrl = ta.str.contains(r'maximum residue|\bmrls?\b|withdrawal (?:time|period)|residue limit')
S = {'P': d.urut_jalur.notna()}
for m in ('AQ', 'LA'):
    for tr in ('A', 'B'): S[f'J_{m}_{tr}'] = (d.nAB > 0) & (d.matriks == m) & (d.trad == tr)
A, B_ = d.trad == 'A', d.trad == 'B'; aq, la = d.matriks == 'AQ', d.matriks == 'LA'
S['DA_ikan'] = A & aq & j.str.contains(r'fish|salmon|trout|tilapia|carp|catfish|bream|bass'); S['DA_udang'] = A & aq & j.str.contains('shrimp|prawn')
S['DA_air'] = A & aq & j.str.contains(r'\bwaters?\b|sediment|fishpond'); S['DT_tanah'] = A & la & j.str.contains('soil'); S['DT_pupuk'] = A & la & j.str.contains('manure|slurry|litter')
S['DT_tanaman'] = A & la & j.str.contains('vegetable|crop|lettuce|plant|fruit|cereal|rice')
S['R_AQ'] = mrl & aq & ~j.str.contains(DET); S['R_tanaman'] = mrl & la & j.str.contains('vegetable|crop|lettuce|plant|fruit|rice|uptake|wheat|maize')
S['H_AQ'] = (d.trad == 'REM') & aq; S['H_LA'] = (d.trad == 'REM') & la; S['S_AQ'] = B_ & aq & kadar; S['S_LA'] = B_ & la & kadar
O = []
for s, m in S.items():
    x = d[m & art].copy(); x['slot'] = s
    x = x.sort_values(['nAB', 'skor', 'EID'], ascending=[False, False, True]) if s[0] == 'J' else x.sort_values(['skor', 'EID'], ascending=[False, True])
    x['peringkat'] = range(1, len(x) + 1); O.append(x)
o = pd.concat(O); o[['slot', 'peringkat', 'EID', 'DOI', 'th', 'gol', 'skor', 'lok', 'cit', 'nAB', 'urut_jalur', 'trad', 'matriks', 'klaster', 'B1', 'Title', 'Source title', 'Authors']].to_csv(os.path.join(DASAR, '04_studi_inti', 'calon_per_slot.csv'), index=False)
for s, x in o.groupby('slot', sort=False):
    print('\n##', s, len(x)); x = x.sort_values('urut_jalur') if s == 'P' else x.head(16)
    for _, r in x.iterrows(): print(r.peringkat, r.EID[7:], r.th, r.skor, int(r.lok), int(r.cit), 'AB', r.nAB, r.trad, '|', r.Title[:140], '|', r['Authors'].split(';')[0])
