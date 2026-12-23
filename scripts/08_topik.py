"""BERTopic pada dua embedding: UMAP + HDBSCAN + c-TF-IDF; kestabilan antarseed; konsensus antarmodel; tren; triangulasi dengan coupling."""
from umum import *
import umap, hdbscan, warnings, itertools
warnings.filterwarnings('ignore')
from bertopic.vectorizers import ClassTfidfTransformer
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.decomposition import NMF
from sklearn.metrics import adjusted_rand_score as ARI, normalized_mutual_info_score as NMI
from scipy.stats import kendalltau
from concurrent.futures import ProcessPoolExecutor
V = os.path.join(DASAR, '03_analisis', 'vektor'); SEEDS = [SEED + i for i in range(10)]; MCS = (15, 20, 25, 30, 40)
def satu(a):
    X, s = a; U = umap.UMAP(n_neighbors=15, n_components=5, min_dist=0.0, metric='cosine', random_state=s).fit_transform(X)
    return {m: hdbscan.HDBSCAN(min_cluster_size=m, min_samples=5, metric='euclidean', cluster_selection_method='eom').fit_predict(U.astype(float)) for m in MCS}
def npmi(tops, Xb, idx):
    n = Xb.shape[0]; o = []
    for t in tops:
        for a, b in itertools.combinations([idx[w] for w in t[:10] if w in idx], 2):
            pa, pb = Xb[:, a].mean(), Xb[:, b].mean(); pab = Xb[:, a].multiply(Xb[:, b]).mean(); o.append(-1 if pab == 0 else np.log(pab / pa / pb) / -np.log(pab))
    return float(np.mean(o))
if __name__ == '__main__':
    d = muat(); L = {}
    for nm in ('qwen3-embedding-8b', 'gemini-embedding-2'):
        z = np.load(os.path.join(V, nm + '.npz')); assert z['EID'].tolist() == d.EID.tolist(); L[nm] = z['X']
    with ProcessPoolExecutor(5) as px: R = {nm: list(px.map(satu, [(X, s) for s in SEEDS])) for nm, X in L.items()}
    q, g = R['qwen3-embedding-8b'], R['gemini-embedding-2']; sap = []
    for m in MCS:
        for nm, r in R.items():
            ar = [ARI(r[i][m], r[j][m]) for i in range(10) for j in range(i)]
            sap.append([nm, m, np.median([x[m].max() + 1 for x in r]), round(np.mean([(x[m] < 0).mean() for x in r]), 3), round(np.mean(ar), 3), round(np.min(ar), 3), round(np.mean([ARI(a[m], b[m]) for a in q for b in g]), 3)])
    sap = pd.DataFrame(sap, columns=['model', 'min_cluster', 'topik_median', 'pencilan', 'ARI_seed', 'ARI_seed_min', 'ARI_antarmodel']); sap.to_csv(os.path.join(H, 'topik_sapuan.csv'), index=False); print(sap.to_string())
    k = sap.groupby('min_cluster')[['ARI_seed', 'ARI_antarmodel']].mean().mean(axis=1); m = int(k.idxmax()); print('min_cluster dipilih (rata ARI antarseed dan antarmodel tertinggi):', m)
    pilih = {nm: max(r, key=lambda x: np.mean([ARI(x[m], y[m]) for y in r]))[m] for nm, r in R.items()}
    a, b = pilih.values(); print('ARI antarmodel terpilih', round(ARI(a, b), 3), 'NMI', round(NMI(a, b), 3))
    buang = ['antibiotic', 'antibiotics', 'study', 'studies', 'results', 'used', 'using', 'elsevier', 'rights', 'reserved', 'ltd', 'b.v', 'copyright', 'et', 'al', 'authors', 'license', 'springer', 'nature', 'wiley']
    from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS as S
    teks = (d.Title + ' ' + d.abstrak).str.lower(); cv = CountVectorizer(stop_words=list(S | set(buang)), ngram_range=(1, 2), min_df=10, max_df=.5, token_pattern=r'(?u)\b[a-z][a-z\-]+\b'); C = cv.fit_transform(teks); W = np.array(cv.get_feature_names_out()); idx = {w: i for i, w in enumerate(W)}; Xb = (C > 0).astype(float).tocsc()
    def kata(l):
        u = [t for t in np.unique(l) if t >= 0]; import scipy.sparse as sp
        T = sp.vstack([sp.csr_matrix(C[l == t].sum(0)) for t in u]); T = ClassTfidfTransformer(reduce_frequent_words=True).fit_transform(T).toarray(); return {t: W[np.argsort(-T[i])[:12]].tolist() for i, t in enumerate(u)}
    ka, kb = kata(a), kata(b); mutu = []
    for nm, kk in zip(L, (ka, kb)): v = list(kk.values()); mutu.append([nm, len(v), round(npmi(v, Xb, idx), 3), round(len({w for t in v for w in t[:10]}) / (10 * len(v)), 3)])
    n = NMF(len(ka), random_state=SEED, init='nndsvda', max_iter=500); tf = TfidfVectorizer(vocabulary=cv.vocabulary_, ngram_range=(1, 2), token_pattern=r'(?u)\b[a-z][a-z\-]+\b').fit_transform(teks); n.fit(tf); v = [W[np.argsort(-x)[:10]].tolist() for x in n.components_]; mutu.append(['NMF_pembanding', len(v), round(npmi(v, Xb, idx), 3), round(len({w for t in v for w in t}) / (10 * len(v)), 3)])
    print(pd.DataFrame(mutu, columns=['model', 'topik', 'NPMI', 'keragaman']).to_string())
    kl = pd.read_csv(os.path.join(H, 'dokumen_klaster.csv'), dtype=str).set_index('EID').klaster_bc.reindex(d.EID).astype(int).values
    O = pd.crosstab(a, b); kons = []; rng = np.random.default_rng(SEED); lab = np.full(len(d), -1)
    for t in ka:
        o = O.loc[t].drop(-1, errors='ignore'); u = o.idxmax(); n1, n2, n12 = (a == t).sum(), (b == u).sum(), o[u]; ok = n12 / n1 >= .5 and n12 / n2 >= .5
        s = (a == t) & (b == u); kons.append(dict(topik_q=t, topik_g=u, n_q=n1, n_g=n2, irisan=n12, porsi_q=round(n12 / n1, 2), porsi_g=round(n12 / n2, 2), konsensus=ok, kata='; '.join(ka[t][:10]), judul_pusat=' || '.join(d.Title[s].iloc[np.argsort(-(L['qwen3-embedding-8b'][s] @ L['qwen3-embedding-8b'][s].mean(0)))[:3]])))
        if ok: lab[s] = t
    ko = pd.DataFrame(kons); th = np.arange(2010, 2026)
    for i, r in ko.iterrows():
        if not r.konsensus: continue
        y = np.array([(lab[d.th == x] == r.topik_q).mean() for x in th]); tau, p = kendalltau(th, y)
        s = lab == r.topik_q; ko.loc[i, ['tau', 'p', 'porsi_2010_15', 'porsi_2020_26']] = [round(tau, 2), round(p, 4), round(s[(d.th >= 2010) & (d.th <= 2015)].mean(), 3), round(s[d.th >= 2020].mean(), 3)]
        ko.loc[i, 'tradisi'] = str(d.trad[s].value_counts(normalize=True).round(2).head(3).to_dict()); ko.loc[i, 'matriks'] = str(d.matriks[s].value_counts(normalize=True).round(2).to_dict()); ko.loc[i, 'klaster_coupling'] = str(pd.Series(kl[s]).value_counts(normalize=True).round(2).head(2).to_dict())
    from statsmodels.stats.multitest import multipletests
    j = ko.konsensus; ko.loc[j, 'p_BH'] = multipletests(ko.p[j].astype(float), method='fdr_bh')[1].round(4)
    ko.to_csv(os.path.join(H, 'topik_konsensus.csv'), index=False); d.assign(topik_q=a, topik_g=b, topik_konsensus=lab, klaster_bc=kl)[['EID', 'th', 'trad', 'matriks', 'topik_q', 'topik_g', 'topik_konsensus', 'klaster_bc']].to_csv(os.path.join(H, 'topik_dokumen.csv'), index=False)
    print('konsensus', j.sum(), 'dari', len(ko), 'mencakup', (lab >= 0).sum(), 'dok', 'NMI topik vs coupling', round(NMI(lab[(lab >= 0) & (kl > 0)], kl[(lab >= 0) & (kl > 0)]), 3)); pd.set_option('display.width', 300, 'display.max_colwidth', 400)
    for _, r in ko.iterrows(): print('\n', r.drop('judul_pusat').dropna().to_dict(), '\n   ', r.judul_pusat[:330])
