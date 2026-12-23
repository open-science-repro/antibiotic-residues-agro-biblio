"""Kestabilan bootstrap per resolusi: dasar pemilihan resolusi coupling dan ko-sitasi."""
from importlib import import_module
k = import_module('03_klaster'); from umum import *; import scipy.sparse as sp
from concurrent.futures import ProcessPoolExecutor
if __name__ == '__main__':
    d = muat(); r = rujukan(d); r = r[r.kunci != ''].drop_duplicates(['EID', 'kunci']); ei = {e: i for i, e in enumerate(d.EID)}; kk, ku = pd.factorize(r.kunci)
    M = sp.csr_matrix((np.ones(len(r)), (r.EID.map(ei), kk)), shape=(len(d), len(ku))); W = k.coupling(M); _, lab = sp.csgraph.connected_components(W); g = lab == np.bincount(lab).argmax()
    W = W[g][:, g]; Mi = M[g]; Q, _ = k.cocit(M, 10); b = []
    with ProcessPoolExecutor(8) as px:
        for j, A, X in (('bc', W, Mi), ('cc', Q, M)):
            for res in (.6, .7, .8, .9, 1, 1.1, 1.2, 1.3, 1.5):
                P = list(px.map(k._seed, [(A, res, SEED + s) for s in range(50)])); best = max(P, key=lambda p: p[2])[0]
                ab = [k.ARI(best, x) for x in px.map(k._boot, [(X, res, SEED + s, j, 10) for s in range(50)])]
                z = np.bincount(best); b.append([j, res, len(z), int((z >= .02 * len(best)).sum()), sorted(z.tolist(), reverse=True)[:9], round(np.mean([k.ARI(best, p[0]) for p in P]), 3), round(np.mean(ab), 3), *np.percentile(ab, [2.5, 97.5]).round(3)])
    t = pd.DataFrame(b, columns=['jaringan', 'resolusi', 'klaster', 'klaster_min2persen', 'ukuran', 'ARI_seed_vs_terbaik', 'ARI_bootstrap', 'bawah', 'atas']); t.to_csv(os.path.join(H, 'stabilitas_resolusi.csv'), index=False); print(t.to_string())
