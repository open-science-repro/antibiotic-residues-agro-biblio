"""Main path: SPC di jaringan sitasi langsung; global dan key-route; siklus tahun sama dibuang."""
from umum import *
import igraph as ig
def spc(g):
    o = g.topological_sorting(); f = [0] * g.vcount(); b = [0] * g.vcount()
    for v in o: f[v] = sum(f[x] for x in g.predecessors(v)) or 1
    for v in reversed(o): b[v] = sum(b[x] for x in g.successors(v)) or 1
    return [f[e.source] * b[e.target] for e in g.es], o
def jalur(g, w, o, mulai=None, akhir=None):
    """Lintasan berbobot terbesar; mulai/akhir membatasi ujung."""
    import math
    best = [(0, None)] * g.vcount()
    for v in o:
        c = [(best[g.es[e].source][0] + w[e], e) for e in g.incident(v, 'in') if best[g.es[e].source][0] > -math.inf]
        best[v] = (-math.inf, None) if mulai is not None and v != mulai and not c else ((0, None) if (v == mulai or not c) else max(c))
        if v == mulai: best[v] = (0, None)
    t = akhir if akhir is not None else max(range(g.vcount()), key=lambda v: best[v][0]); p = []
    while best[t][1] is not None: p.append(best[t][1]); t = g.es[best[t][1]].source
    return p[::-1]
def bangun(d, e):
    ix = {x: i for i, x in enumerate(d.EID)}; g = ig.Graph(n=len(d), edges=[(ix[b], ix[a]) for a, b in e], directed=True)  # dikutip -> pengutip
    c = g.connected_components('strong').membership; n = [x.index for x in g.es if c[x.source] == c[x.target]]; g.delete_edges(n)
    return g, len(n)
def keyroute(g, w, o, k):
    S = set()
    for e in sorted(range(g.ecount()), key=lambda x: -w[x])[:k]:
        s, t = g.es[e].tuple; S.add(e); S |= set(jalur(g, w, o, akhir=s)) | set(jalur(g, w, o, mulai=t))
    return S
if __name__ == '__main__':
    d = muat(); info = {}; out = []
    for nm, D in (('utama', d), ('tanpa_B1', muat(tanpa_b1=True)), ('tradisi_A', d[d.trad.isin(['A', 'AB'])].reset_index(drop=True)), ('tradisi_B', d[d.trad.isin(['B', 'AB'])].reset_index(drop=True))):
        e, _ = tautan(D); g, nb = bangun(D, e); w, o = spc(g); gl = jalur(g, w, o); info[nm] = {'simpul': g.vcount(), 'tautan': g.ecount(), 'dibuang_siklus': nb, 'DAG': g.is_dag()}
        sets = {'global': set(gl)}
        for k in (1, 10, 20, 30): sets[f'key_route_{k}'] = keyroute(g, w, o, k)
        for s, E in sets.items():
            vs = sorted({v for x in E for v in g.es[x].tuple}, key=lambda v: D.th[v]); info[nm][s] = {'simpul': len(vs), 'tradisi': D.trad.iloc[vs].value_counts().to_dict(), 'matriks': D.matriks.iloc[vs].value_counts().to_dict()}
            out += [dict(korpus=nm, jalur=s, EID=D.EID[v], th=D.th[v], trad=D.trad[v], matriks=D.matriks[v], judul=D.Title[v], penulis1=D.Authors[v].split(';')[0]) for v in vs]
        if nm == 'utama': pd.DataFrame([(D.EID[x.source], D.EID[x.target], str(w[x.index])) for x in g.es], columns=['from', 'to', 'spc']).to_csv(os.path.join(H, 'spc_tautan.csv'), index=False)
    r = pd.DataFrame(out); r.to_csv(os.path.join(H, 'jalur_utama.csv'), index=False); json.dump(info, open(os.path.join(H, 'jalur_utama_info.json'), 'w'), indent=1); print(json.dumps(info))
    for nm in ('utama', 'tanpa_B1', 'tradisi_A', 'tradisi_B'): print('\n', nm); print(r[(r.korpus == nm) & (r.jalur == 'global')][['th', 'trad', 'matriks', 'penulis1', 'judul']].assign(judul=lambda x: x.judul.str[:120]).to_string(index=False))
