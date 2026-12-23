"""Proporsi dokumen tiap tradisi yang mengutip acuan seleksi resistansi dan acuan regulasi residu (daftar pustaka lengkap)."""
from umum import *
from scipy.stats import fisher_exact
import importlib.util
def wilson(k, n):
    z = 1.959964; p = k / n; c = (p + z * z / 2 / n) / (1 + z * z / n); h = z * ((p * (1 - p) / n + z * z / 4 / n / n) ** .5) / (1 + z * z / n); return [round(100 * x, 1) for x in (p, c - h, c + h)]
AC = {'seleksi_ambang': r'selection of resistant bacteria at very low|predicted to select for resistant|microbiological effects of sublethal|antibiotic resistance at very low antibiotic|multidrug resistance plasmid by sublethal|novel insights into selection for antibiotic resistance|integrating human and environmental health in antibiotic risk|science-based targets for antibiotics|selection for antibiotic resistance|minimal selective concentration|selective concentration',
      'regulasi_residu': r'37/2010|2377/90|470/2009|maximum residue limit|2002/657|2021/808|96/23/ec|cac/mrl|cxm 2|codex.*residue|residue.*codex'}
if __name__ == '__main__':
    d = muat(); r = rujukan(d); ada = set(r.EID); b = []
    for nm, rx in AC.items():
        raw = r.raw.str.lower(); hit = set(r.EID[raw.str.contains(rx)]); d[nm] = d.EID.isin(hit)
        for lab, D in (('semua', d), ('tanpa_B1', d[~d.B1]), ('AQ', d[d.matriks == 'AQ']), ('LA', d[d.matriks == 'LA']), ('2012+', d[d.th >= 2012])):
            D = D[D.EID.isin(ada)]; t = {}
            for g in ('A', 'B', 'OCC', 'REM'):
                s = D[D.trad == g]; k = int(s[nm].sum()); t[g] = (k, len(s)); b.append([nm, lab, g, k, len(s), *wilson(k, len(s))])
            (a1, n1), (b1, n2) = t['A'], t['B']; b[-4] += [fisher_exact([[a1, n1 - a1], [b1, n2 - b1]])[1]]
        print(nm, r.raw[raw.str.contains(rx)].str[:120].value_counts().head(12).to_string())
    t = pd.DataFrame(b, columns=['acuan', 'korpus', 'tradisi', 'k', 'n', 'persen', 'bawah', 'atas', 'p_Fisher_A_vs_B']); t.to_csv(os.path.join(H, 'acuan_seleksi_regulasi.csv'), index=False); print(t.to_string())
    k = d[d.seleksi_ambang & d.regulasi_residu]; print('mengutip keduanya', len(k)); print(k[['th', 'trad', 'matriks', 'Title']].to_string())
