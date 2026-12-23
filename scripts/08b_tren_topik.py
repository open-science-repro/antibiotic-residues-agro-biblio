"""Tren topik konsensus: regresi logistik keanggotaan atas tahun, 2010-2025 (IK Wald), menggantikan IK bootstrap tau yang bias ke nol."""
from umum import *
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests
t = pd.read_csv(os.path.join(H, 'topik_dokumen.csv')); k = pd.read_csv(os.path.join(H, 'topik_konsensus.csv')); s = t[t.th.between(2010, 2025)]; b = []
for _, r in k[k.konsensus].iterrows():
    y = (s.topik_konsensus == r.topik_q).astype(float); m = sm.Logit(y, sm.add_constant(s.th - 2017.5)).fit(disp=0); lo, hi = np.exp(m.conf_int().iloc[1]); b.append([r.topik_q, '; '.join(r.kata.split('; ')[:5]), int((t.topik_konsensus == r.topik_q).sum()), round(np.exp(m.params.iloc[1]), 3), round(lo, 3), round(hi, 3), m.pvalues.iloc[1]])
b = pd.DataFrame(b, columns=['topik', 'kata', 'n', 'OR_per_tahun', 'bawah', 'atas', 'p']); b['p_BH'] = multipletests(b.p, method='fdr_bh')[1].round(4); b.p = b.p.round(5)
b.to_csv(os.path.join(H, 'topik_tren.csv'), index=False); print(b.to_string())
x = pd.crosstab(t.topik_konsensus, t.trad); print(x)
