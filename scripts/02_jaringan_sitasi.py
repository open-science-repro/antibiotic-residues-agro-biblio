"""Uji sitasi antartradisi terhadap model nol pelestari derajat dan waktu (M1) dan juga matriks (M2)."""
from umum import *
import numpy as np, sys, json
NN, NB = 1000, 1000
def uji(d, e, kol='trad', A='A', B='B', stratum=None, nn=NN, seed=SEED, pengutip=None):
    """e: daftar (pengutip, dikutip). stratum: kolom dokumen dikutip yang harus sama saat bertukar."""
    rng = np.random.default_rng(seed)
    id_ = {x: i for i, x in enumerate(d.EID)}; th = d.th.values; g = d[kol].values
    if pengutip is not None: e = [x for x in e if pengutip(x[0])]
    u = np.array([id_[a] for a, _ in e]); v0 = np.array([id_[b] for _, b in e]); v = v0.copy(); m = len(u); n = len(d)
    st = d[stratum].values if stratum else np.zeros(n, int)
    grup = [np.where(st[v] == s)[0] for s in np.unique(st[v])]; grup = [x for x in grup if len(x) > 1]
    p = np.array([len(x) for x in grup], float); p /= p.sum()
    ada = set((u * n + v).tolist())
    ga, gb = g[u] == A, g[u] == B
    def hitung(v):
        ta, tb = g[v] == A, g[v] == B
        return np.array([(ga & tb).sum(), (gb & ta).sum(), (ga & ta).sum(), (gb & tb).sum()])
    def kocok(v, k):
        s = 0
        gs = rng.choice(len(grup), size=k, p=p); r1 = rng.random(k); r2 = rng.random(k)
        for gi, a, b in zip(gs, r1, r2):
            G = grup[gi]; i = G[int(a * len(G))]; j = G[int(b * len(G))]
            ui, uj, vi, vj = u[i], u[j], v[i], v[j]
            if ui == uj or vi == vj or ui == vj or uj == vi: continue
            if th[vj] > th[ui] or th[vi] > th[uj]: continue
            k1, k2 = int(ui) * n + int(vj), int(uj) * n + int(vi)
            if k1 in ada or k2 in ada: continue
            ada.discard(int(ui) * n + int(vi)); ada.discard(int(uj) * n + int(vj)); ada.add(k1); ada.add(k2)
            v[i], v[j] = vj, vi; s += 1
        return s
    ob = hitung(v0); kocok(v, 20 * m); N = np.empty((nn, 4))
    # rata-rata nol per pengutip (untuk bootstrap dokumen pengutip)
    ex = np.zeros((n, 2)); 
    for t in range(nn):
        kocok(v, 3 * m); N[t] = hitung(v)
        np.add.at(ex[:, 0], u[ga & (g[v] == B)], 1); np.add.at(ex[:, 1], u[gb & (g[v] == A)], 1)
    ex /= nn
    obn = np.zeros((n, 2)); np.add.at(obn[:, 0], u[ga & (g[v0] == B)], 1); np.add.at(obn[:, 1], u[gb & (g[v0] == A)], 1)
    aktif = np.unique(u); bs = []
    for _ in range(NB):
        s = rng.choice(aktif, len(aktif)); o_, e_ = obn[s].sum(0), ex[s].sum(0); bs.append([o_.sum() / e_.sum(), o_[0] / e_[0] if e_[0] else np.nan, o_[1] / e_[1] if e_[1] else np.nan])
    lo, hi = np.nanpercentile(bs, [2.5, 97.5], axis=0)
    T = np.c_[N[:, 0] + N[:, 1], N]; O = np.r_[ob[0] + ob[1], ob]; M = T.mean(0)
    pv = [(1 + (np.abs(T[:, i] - M[i]) >= abs(O[i] - M[i])).sum()) / (nn + 1) for i in range(5)]
    # autokorelasi lag-1 antarjaringan nol
    x = T[:, 0] - M[0]; ak = float((x[1:] * x[:-1]).sum() / (x ** 2).sum())
    nama = ['A<->B', 'A->B', 'B->A', 'A->A', 'B->B']; out = []
    for i, nm in enumerate(nama):
        out.append({'arah': nm, 'teramati': int(O[i]), 'harapan': round(M[i], 1), 'sd_nol': round(T[:, i].std(ddof=1), 2), 'OE': round(O[i] / M[i], 3) if M[i] else None,
                    'IK95_bawah': round(lo[i], 3) if i < 3 else None, 'IK95_atas': round(hi[i], 3) if i < 3 else None, 'p': round(pv[i], 4)})
    return out, {'n_tautan': m, 'n_A': int((g == A).sum()), 'n_B': int((g == B).sum()), 'autokorelasi_lag1': round(ak, 3), 'tautan_tertukar': round(float((v != v0).mean()), 3)}
if __name__ == '__main__':
    import warnings; warnings.filterwarnings('ignore')
    from concurrent.futures import ProcessPoolExecutor
    d = muat(); e, _ = tautan(d); eo, _ = tautan(d, True)
    d1 = muat(tanpa_b1=True); dr = muat(tanpa_review=True)
    aq, la = d[d.matriks == 'AQ'].reset_index(drop=True), d[d.matriks == 'LA'].reset_index(drop=True)
    d15 = d[d.th <= 2015].reset_index(drop=True)
    baru = d.copy(); 
    d['AB2'] = d.trad.replace('AB', 'B'); d['AB3'] = d.trad.replace('AB', 'A')
    tg = {}
    def T(nm, D, E, **k):
        for mm, st in (('M1', None), ('M2', 'matriks')): tg[(nm, mm)] = (D, E, dict(k, stratum=st))
    T('utama', d, e); T('tanpa_B1', d1, tautan(d1)[0]); T('tanpa_review', dr, tautan(dr)[0]); T('tautan_Scopus+OpenAlex', d, eo)
    muda = set(d.EID[d.th >= 2016]); T('pengutip_2016_2026', d, [x for x in e if x[0] in muda]); T('pengutip_2000_2015', d, [x for x in e if x[0] not in muda])
    T('kutub_dari_judul_saja', d, e, kol='trad_judul')
    T('ganda_AB_masuk_B', d, e, kol='AB2'); T('ganda_AB_masuk_A', d, e, kol='AB3')
    tg[('hanya_akuakultur', 'M1')] = (aq, tautan(aq)[0], {}); tg[('hanya_tanah_tanaman_pupuk', 'M1')] = (la, tautan(la)[0], {})
    # pembanding: pasangan tradisi lain, dengan M2
    for a, b in (('A', 'OCC'), ('A', 'REM'), ('REM', 'B'), ('OCC', 'B'), ('OCC', 'REM')):
        for mm, st in (('M1', None), ('M2', 'matriks')): tg[(f'pasangan_{a}_{b}', mm)] = (d, e, dict(A=a, B=b, stratum=st))
    brs, info = [], {}
    with ProcessPoolExecutor(8) as px:
        fu = {k: px.submit(uji, *v[:2], **v[2]) for k, v in tg.items()}
        for k, f in fu.items():
            o, i = f.result(); info['|'.join(k)] = i
            brs += [dict(analisis=k[0], model=k[1], **x) for x in o]
    r = pd.DataFrame(brs); r.to_csv(os.path.join(H, 'uji_sitasi_antartradisi.csv'), index=False)
    json.dump(info, open(os.path.join(H, 'uji_sitasi_info.json'), 'w'), indent=1)
    print(r[r.arah.isin(['A<->B', 'A->B', 'B->A'])].to_string()); print(json.dumps(info['utama|M2']))
