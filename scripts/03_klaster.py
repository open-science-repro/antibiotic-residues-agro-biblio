"""Coupling bibliografis dan ko-sitasi; Leiden; sapuan resolusi; kestabilan antarseed dan bootstrap."""
from umum import *
import igraph as ig, leidenalg as la, scipy.sparse as sp, collections, json
from sklearn.metrics import adjusted_rand_score as ARI, adjusted_mutual_info_score as AMI
from concurrent.futures import ProcessPoolExecutor
def leiden(A, res, seed):
    A = sp.triu(A, 1).tocoo(); g = ig.Graph(n=A.shape[0], edges=list(zip(A.row.tolist(), A.col.tolist())))
    p = la.find_partition(g, la.RBConfigurationVertexPartition, weights=A.data.tolist(), resolution_parameter=res, seed=seed, n_iterations=-1)
    m = np.array(p.membership); return m, g.modularity(m.tolist(), weights=A.data.tolist()), p.quality()
def coupling(M):
    """Kosinus atas matriks dokumen x rujukan; hanya pasangan berbagi >= 2 rujukan."""
    M = M.tocsr(); C = (M @ M.T).tocsr(); C.setdiag(0); C.data[C.data < 2] = 0; C.eliminate_zeros()
    n = np.sqrt(np.asarray(M.multiply(M).sum(1)).ravel()); n[n == 0] = 1; D = sp.diags(1 / n); return (D @ C @ D).tocsr()
def cocit(M, minimal):
    c = np.asarray(M.sum(0)).ravel(); k = np.where(c >= minimal)[0]; X = M[:, k]; C = (X.T @ X).tocsr(); C.setdiag(0); C.eliminate_zeros()
    n = sp.diags(1 / np.sqrt(c[k])); return (n @ C @ n).tocsr(), k
def _seed(a): return leiden(*a)
def _boot(a):
    M, res, s, jenis, minimal = a; rng = np.random.default_rng(s)
    if jenis == 'bc': ko = rng.choice(M.shape[1], M.shape[1]); w = sp.diags((np.bincount(ko, minlength=M.shape[1]) > 0).astype(float)); return leiden(coupling(M @ w), res, s)[0]
    br = np.bincount(rng.choice(M.shape[0], M.shape[0]), minlength=M.shape[0]).astype(float); c0 = np.asarray(M.sum(0)).ravel(); k = np.where(c0 >= minimal)[0]
    X = M[:, k]; C = (X.T @ sp.diags(br) @ X).tocsr(); c = C.diagonal().copy(); C.setdiag(0); C.eliminate_zeros(); c[c == 0] = 1; n = sp.diags(1 / np.sqrt(c)); return leiden(n @ C @ n, res, s)[0]
if __name__ == '__main__':
    d = muat(); r = rujukan(d); r = r[r.kunci != ''].drop_duplicates(['EID', 'kunci'])
    ei = {e: i for i, e in enumerate(d.EID)}; kk, ku = pd.factorize(r.kunci)
    M = sp.csr_matrix((np.ones(len(r)), (r.EID.map(ei), kk)), shape=(len(d), len(ku)))
    W = coupling(M); deg = np.asarray((W > 0).sum(1)).ravel(); inti = np.where(deg > 0)[0]; W = W[inti][:, inti]; Mi = M[inti]
    nco, lab = sp.csgraph.connected_components(W); bes = np.bincount(lab).argmax(); g_ = lab == bes; inti = inti[g_]; W = W[g_][:, g_]; Mi = Mi[g_]
    MIN = 10; Q, kq = cocit(M, MIN)
    hasil = {'dokumen': len(d), 'rujukan_unik': len(ku), 'bc_simpul_komponen_utama': len(inti), 'bc_tautan': int(W.nnz / 2), 'ko_sitasi_min': MIN, 'ko_sitasi_simpul': len(kq), 'ko_sitasi_tautan': int(Q.nnz / 2)}
    PART = {}
    with ProcessPoolExecutor(8) as px:
        for jenis, A, X in (('bc', W, Mi), ('cc', Q, M)):
            sap = []
            for res in (.4, .6, .8, 1, 1.2, 1.5):
                P = list(px.map(_seed, [(A, res, SEED + s) for s in range(20)])); ms = [p[0] for p in P]
                ar = [ARI(ms[i], ms[j]) for i in range(20) for j in range(i)]
                sap.append({'resolusi': res, 'klaster': float(np.median([m.max() + 1 for m in ms])), 'klaster_>=2%': float(np.median([(np.bincount(m) >= .02 * len(m)).sum() for m in ms])), 'modularitas': round(float(np.mean([p[1] for p in P])), 3), 'ARI_antarseed': round(float(np.mean(ar)), 3), 'ARI_min': round(float(np.min(ar)), 3)})
            hasil[jenis] = {'sapuan': sap}
            # resolusi utama = kestabilan bootstrap tertinggi (stabilitas_resolusi.csv); bc juga dipetakan halus
            for nama, res in ((('bc_kasar', .6), ('bc_halus', 1.1)) if jenis == 'bc' else (('cc', .8),)):
                P = list(px.map(_seed, [(A, res, SEED + s) for s in range(100)])); best = max(P, key=lambda p: p[2]); ms = [p[0] for p in P]
                ar = [ARI(ms[i], ms[j]) for i in range(100) for j in range(i)]
                bt = list(px.map(_boot, [(X, res, SEED + s, jenis, MIN) for s in range(100)])); ab = [ARI(best[0], b) for b in bt]
                ukur = np.argsort(-np.bincount(best[0])); baru = {o: i + 1 for i, o in enumerate(ukur)}; m = np.array([baru[x] for x in best[0]]); jac = {}
                for c in range(1, m.max() + 1):
                    s = m == c; jac[c] = round(float(np.mean([max(((s & (b == q)).sum() / (s | (b == q)).sum()) for q in np.unique(b[s])) for b in bt])), 2)
                PART[nama] = m
                hasil[nama] = {'resolusi': res, 'klaster': int(m.max()), 'ukuran': np.bincount(m)[1:].tolist(), 'modularitas': round(best[1], 3), 'ARI_100_seed_rata': round(float(np.mean(ar)), 3), 'ARI_100_seed_min': round(float(np.min(ar)), 3),
                               'ARI_bootstrap_rata': round(float(np.mean(ab)), 3), 'ARI_bootstrap_IK95': np.percentile(ab, [2.5, 97.5]).round(3).tolist(), 'jaccard_bootstrap': jac}
    mk, mb, mc = PART['bc_kasar'], PART['bc_halus'], PART['cc']
    d['klaster_kasar'] = 0; d.loc[inti, 'klaster_kasar'] = mk
    d['klaster_bc'] = 0; d.loc[inti, 'klaster_bc'] = mb; d['kekuatan_bc'] = 0.0; d.loc[inti, 'kekuatan_bc'] = np.asarray(W.sum(1)).ravel()
    e, _ = tautan(d); lcs = collections.Counter(b for _, b in e); d['sitasi_lokal'] = d.EID.map(lcs).fillna(0).astype(int)
    d[['EID', 'DOI', 'Title', 'th', 'Source title', 'Cited by', 'sitasi_lokal', 'trad', 'matriks', 'B1', 'klaster_kasar', 'klaster_bc', 'kekuatan_bc']].to_csv(os.path.join(H, 'dokumen_klaster.csv'), index=False)
    cn = np.asarray(M.sum(0)).ravel()[kq]; raw = r.groupby('kunci').raw.first()
    cc = pd.DataFrame({'kunci': [ku[i] for i in kq], 'dikutip': cn.astype(int), 'klaster_cc': mc}); cc['rujukan'] = cc.kunci.map(raw); cc.sort_values(['klaster_cc', 'dikutip'], ascending=[1, 0]).to_csv(os.path.join(H, 'kositasi_klaster.csv'), index=False)
    for n_, m_ in (('kasar', mk), ('halus', mb)):
        hasil[f'AMI_{n_}_vs_tradisi'] = round(AMI(m_, d.trad.values[inti]), 3); hasil[f'AMI_{n_}_vs_matriks'] = round(AMI(m_, d.matriks.values[inti]), 3)
    print(pd.crosstab(d.klaster_kasar, [d.matriks])); print(pd.crosstab(d.klaster_kasar, d.trad)); print(pd.crosstab(d.klaster_kasar, d.klaster_bc))
    json.dump(hasil, open(os.path.join(H, 'klaster_parameter.json'), 'w'), indent=1); print(json.dumps(hasil))
    from sklearn.feature_extraction.text import CountVectorizer
    v = CountVectorizer(ngram_range=(1, 2), stop_words='english', min_df=8, binary=True); X = v.fit_transform(d.Title + ' ' + d['Author Keywords']); N = np.array(v.get_feature_names_out())
    for c in range(1, mb.max() + 1):
        s = (d.klaster_bc == c).values
        if s.sum() < 15: continue
        a, b = np.asarray(X[s].mean(0)).ravel(), np.asarray(X[~s].mean(0)).ravel(); t = N[np.argsort(-(a - b))[:14]]
        print(f'\n## BC{c} n={s.sum()} th median {d.th[s].median()}', d.trad[s].value_counts(normalize=True).round(2).to_dict(), d.matriks[s].value_counts(normalize=True).round(2).to_dict(), '\n ', '; '.join(t))
        for _, q in d[s].nlargest(6, 'sitasi_lokal').iterrows(): print('  -', q.sitasi_lokal, q.th, q.Title[:110])
    for c in range(1, mc.max() + 1):
        s = cc[cc.klaster_cc == c].nlargest(7, 'dikutip'); print(f'\n## CC{c} n={(cc.klaster_cc==c).sum()}'); [print('  -', a, b[:170]) for a, b in zip(s.dikutip, s.rujukan)]
