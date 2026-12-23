"""Pemuatan korpus, rujukan, kelompok tradisi dan matriks. Satu masukan: korpus_final.csv."""
import pandas as pd, numpy as np, re, json, os, sys
DASAR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
K = os.path.join(DASAR, '02_korpus'); H = os.path.join(DASAR, '03_analisis', 'hasil')
SEED = 2026
RES = r'resistance gene|resistome|\bargs?\b|resistant bacteria|\barbs?\b|resistant [a-z. ]{0,25}(?:coli|enterococ|vibrio|aeromonas|salmonella|bacter)|-resistant|(?:antibiotic|antimicrobial|multidrug|drug|tetracycline|sulfonamide|quinolone|bacterial) resistan|\bamr\b|integron|mobile genetic|horizontal gene transfer|minimal selective|selective (?:pressure|concentration)|selection (?:pressure|risk)|resistance (?:selection|risk|determinant)'
DET = r'determination|detect(?:ion|ing)|quantif|chromatograph|mass spectromet|\blc[-– ]|hplc|uplc|uhplc|\bms/ms|sensor|sensing|aptamer|aptas|immuno(?:assay|sens|chrom|sorb|affin|mag|fluor|strip)|lateral flow|elisa|\bsers\b|raman|fluoresc\w+ (?:probe|sens|assay)|voltammet|electrochemical (?:detect|determ|sens)|\belectrode|fluorescen\w+ analysis|selective reading|quechers|extraction|multi-?residue|multi-?class|analytical method|method (?:validation|development)|validation of|screening (?:method|of|assay)|rapid (?:analysis|screen)|simultaneous (?:analysis|determ|quant)|imprinted|reference material|assay|monoclonal|nanobod|hapten|chemilumin|capillary electroph'
REG = r'maximum residue|\bmrls?\b|withdrawal (?:time|period)|withdrawal|regulation of|regulatory|legislation|acceptable daily|compliance|official control|residue monitoring|monitoring program'
REM = r'removal|removing|remediat|degradat|degrading|photocataly|adsor|ozon|fenton|oxidation process|electro-?oxid|compost|anaerobic digest|biodegrad|attenuat|dissipat|elimination of antibiotics|treatment of|biochar|bioreactor|wetland|microalga|purification'
OCC = r'occurrence|distribution|residue|fate|risk assessment|uptake|accumulat|concentration|transport|sorption|persistence|pharmacokinetic|depletion|toxicity|usage|use of'
AQ = r'aquacult|maricult|\bfish|shrimp|prawn|tilapia|catfish|salmon|trout|carp\b|seabream|seabass|sea bass|crab\b|shellfish|mussel|oyster|seafood|aquatic product|hatcher|penaeus|aquafarm|crayfish|\beel\b|bullfrog'
LA = r'soil|manure|slurry|crop|compost|lettuce|vegetable|irrigat|farmland|wheat|rice\b|maize|agricultur|litter|biosolid|sludge|plant uptake|digest|feedlot|faeces|feces|horticult|fruit|greenhouse|livestock waste'
def muat(tanpa_b1=False, tanpa_review=False):
    d = pd.read_csv(os.path.join(K, 'korpus_final.csv'), dtype=str).fillna('')
    d['th'] = d.Year.astype(int)
    d['judul_only'] = d.Title.str.lower()
    d['TK'] = (d.Title + ' ; ' + d['Author Keywords']).str.lower()
    d['B1'] = d.kelas_batas.str.contains('B1')
    for kol, sumber in (('trad', 'TK'), ('trad_judul', 'judul_only')):
        x = d[sumber]; j = d.judul_only
        r = x.str.contains(RES); a = j.str.contains(DET) | x.str.contains(REG)
        # 'detection'/'screening'/'quantification' untuk gen atau bakteri resisten bukan kimia analitik
        a &= ~(r & ~j.str.contains(r'residu|determination of (?!anti\w+ resist)|antibiotics? (?:and|in)'))
        d[kol] = np.select([a & r, a, r, j.str.contains(REM)], ['AB', 'A', 'B', 'REM'], 'OCC')
    aq, la = d.judul_only.str.contains(AQ), d.judul_only.str.contains(LA)
    kosong = ~(aq | la)
    ta = d.abstrak.str.lower()
    aq2, la2 = aq | (kosong & ta.str.contains(AQ)), la | (kosong & ta.str.contains(LA))
    d['matriks'] = np.select([aq2 & ~la2, la2 & ~aq2], ['AQ', 'LA'], 'CAMPUR')
    if tanpa_b1: d = d[~d.B1]
    if tanpa_review: d = d[d['Document Type'] != 'Review']
    return d.reset_index(drop=True)
def rujukan(d):
    r = pd.read_csv(os.path.join(K, 'rujukan', 'rujukan_kunci.csv'), dtype=str).fillna('')
    return r[r.EID.isin(d.EID)]
def tautan(d, gabung_oa=False):
    """Tautan sitasi langsung antardokumen korpus; buang diri sendiri, ganda, dan yang melanggar waktu."""
    r = rujukan(d); s = set(d.EID)
    e = set(zip(r.EID, r.EID_dikutip)); e = {x for x in e if x[1] in s and x[0] != x[1]}
    if gabung_oa:
        oa = json.load(open(os.path.join(K, 'openalex', 'oa_per_eid.json')))
        m = {x['oa']['id']: x['EID'] for x in oa if x.get('oa') and (x['sim_judul'] == '' or x['sim_judul'] >= .5) and x['EID'] in s}
        for x in oa:
            if x['EID'] in s and x.get('oa') and (x['sim_judul'] == '' or x['sim_judul'] >= .5):
                for w in x['oa'].get('referenced_works') or []:
                    if w in m and m[w] != x['EID']: e.add((x['EID'], m[w]))
    th = dict(zip(d.EID, d.th))
    buang = [x for x in e if th[x[1]] > th[x[0]]]
    return sorted(e - set(buang)), len(buang)
