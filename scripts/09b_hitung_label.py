"""Sesudah ajudikasi: kappa antarpengode, ketepatan aturan berbobot strata, dan uji utama dengan label ajudikasi.
Masukan (argumen 1 = folder): label_coder1.csv, label_coder2.csv, ajudikasi.csv (id, label). Argumen 2 = folder keluaran."""
from umum import *
from importlib import import_module
import warnings; warnings.filterwarnings('ignore')
from sklearn.metrics import cohen_kappa_score
P, O = sys.argv[1], sys.argv[2]; Q = os.path.join(DASAR, '03_analisis', 'kunci_label_AB'); L = ['A', 'B', 'AB', 'N']
NK = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
rng = np.random.default_rng(SEED)
k = pd.read_csv(os.path.join(Q, 'kunci_sampel.csv'))
def baca(n):
    x = pd.read_csv(os.path.join(P, n), dtype=str)[['id', 'label']]; x['label'] = x.label.str.strip()
    assert len(x) == 240 and set(x.id) == set(k.id) and x.label.isin(L).all(), n
    return x.set_index('id').label
c1, c2, aj = (baca(n).reindex(k.id).values for n in ('label_coder1.csv', 'label_coder2.csv', 'ajudikasi.csv'))
R = {}
R['sepakat'] = float((c1 == c2).mean()); R['kappa'] = cohen_kappa_score(c1, c2, labels=L)
bk = [cohen_kappa_score(c1[i], c2[i], labels=L) for i in (rng.integers(0, 240, 240) for _ in range(2000))]
R['kappa_IK'] = np.nanpercentile(bk, [2.5, 97.5]).tolist()
R['sepakat_berbobot'] = float(np.average(c1 == c2, weights=k.bobot))
k['benar'] = aj; k['aturan'] = k.trad.replace({'OCC': 'N', 'REM': 'N'})
def ukur(x):
    w = x.bobot; o = {'ketepatan': np.average(x.aturan == x.benar, weights=w)}
    for l in ('A', 'B'):
        t = (x.aturan == l) & (x.benar == l); o[f'presisi_{l}'] = w[t].sum() / w[x.aturan == l].sum(); o[f'cakupan_{l}'] = w[t].sum() / max(w[x.benar == l].sum(), 1e-9)
        # salah kutub: aturan menaruh dokumen kutub lawan di kutub ini
        z = 'B' if l == 'A' else 'A'; o[f'lawan_dalam_{l}'] = w[(x.aturan == l) & (x.benar == z)].sum() / w[x.aturan == l].sum()
    return o
R['ukuran'] = ukur(k); g = [x.index.values for _, x in k.groupby(['trad', 'matriks'])]
bs = pd.DataFrame([ukur(k.loc[np.concatenate([rng.choice(i, len(i)) for i in g])].reset_index(drop=True)) for _ in range(2000)])
R['ukuran_IK'] = {c: np.nanpercentile(bs[c], [2.5, 97.5]).round(3).tolist() for c in bs}
pd.crosstab(k.aturan, k.benar, values=k.bobot, aggfunc='sum').fillna(0).round(1).to_csv(os.path.join(O, 'matriks_label_berbobot.csv'))
# jaringan nol M2 disimpan sekali; label diganti-ganti di atasnya
d = muat(); e, _ = tautan(d); J = import_module('02_jaringan_sitasi')
def nol(nn):
    id_ = {x: i for i, x in enumerate(d.EID)}; n = len(d); th = d.th.values; st = d.matriks.values; r = np.random.default_rng(SEED)
    u = np.array([id_[a] for a, _ in e]); v0 = np.array([id_[b] for _, b in e]); v = v0.copy(); m = len(u); ada = set((u * n + v).tolist())
    gr = [np.where(st[v] == s)[0] for s in np.unique(st[v])]; p = np.array([len(x) for x in gr], float); p /= p.sum()
    def kocok(q):
        for gi, a, b in zip(r.choice(len(gr), size=q, p=p), r.random(q), r.random(q)):
            G = gr[gi]; i, j = G[int(a * len(G))], G[int(b * len(G))]; ui, uj, vi, vj = u[i], u[j], v[i], v[j]
            if ui == uj or vi == vj or ui == vj or uj == vi or th[vj] > th[ui] or th[vi] > th[uj]: continue
            k1, k2 = int(ui) * n + int(vj), int(uj) * n + int(vi)
            if k1 in ada or k2 in ada: continue
            ada.discard(int(ui) * n + int(vi)); ada.discard(int(uj) * n + int(vj)); ada.add(k1); ada.add(k2); v[i], v[j] = vj, vi
    kocok(20 * m); V = np.empty((nn, m), np.int16)
    for t in range(nn): kocok(3 * m); V[t] = v
    return u, v0, V
u, v0, V = nol(200)
def oe(a, b):
    f = lambda v: ((a[u] & b[v]) | (b[u] & a[v])).sum(-1)
    o, x = f(v0), f(V).mean(); return o, x, o / x if x else np.nan
g0 = d.trad.values; R['OE_aturan'] = oe(g0 == 'A', g0 == 'B')
# (1) hanya dokumen sampel sebagai kutub, label ajudikasi
idx = d.reset_index().set_index('EID')['index'].reindex(k.EID).values; y = np.full(len(d), '', object); y[idx] = aj
R['OE_sampel_ajudikasi'] = oe(y == 'A', y == 'B'); ya = np.full(len(d), '', object); ya[idx] = k.aturan.values; R['OE_sampel_aturan'] = oe(ya == 'A', ya == 'B')
# (2) simulasi salah label: P(label ajudikasi | strata) dengan Dirichlet (prior 0,5/4 tiap kelas, tidak berlaku pada strata yang disensus); dokumen sampel memakai label ajudikasi
sg = (d.trad + '|' + d.matriks).values; kg = (k.trad + '|' + k.matriks).values; sim = []
for _ in range(NK):
    z = np.empty(len(d), object)
    for s in np.unique(sg):
        i = np.where(sg == s)[0]; c = np.array([(aj[kg == s] == l).sum() for l in L], float)
        z[i] = rng.choice(L, len(i), p=rng.dirichlet(c + .125))
    z[idx] = aj; sim.append(oe(z == 'A', z == 'B')[2])
R['OE_simulasi'] = {'median': float(np.median(sim)), 'IK95': np.percentile(sim, [2.5, 97.5]).tolist(), 'maks': float(max(sim)), 'ulangan': NK}
# (3) hanya dokumen yang aturannya salah pada sampel diperbaiki
w = d.trad.replace({'OCC': 'N', 'REM': 'N'}).values.copy(); w[idx] = aj; R['OE_aturan_dikoreksi_sampel'] = oe(w == 'A', w == 'B')
R = json.loads(json.dumps(R, default=float)); json.dump(R, open(os.path.join(O, 'validasi_label.json'), 'w'), indent=1); print(json.dumps(R, indent=1))
