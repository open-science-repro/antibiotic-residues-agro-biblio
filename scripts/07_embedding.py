"""Vektor judul + abstrak, dua model, dihitung satu kali dan disimpan per potongan sehingga dapat dilanjutkan tanpa membayar ulang."""
from umum import *
import requests, time, hashlib
V = os.path.join(DASAR, '03_analisis', 'vektor'); os.makedirs(V, exist_ok=True)
d = muat(); assert len(d) == 1692
teks = [(t.strip() + '. ' + re.sub(r'\s+', ' ', a).strip()).strip() for t, a in zip(d.Title, d.abstrak)]
B = 64
for model in ('qwen/qwen3-embedding-8b', 'google/gemini-embedding-2'):
    nm = model.split('/')[1]; akhir = os.path.join(V, nm + '.npz')
    if os.path.exists(akhir): print(nm, 'sudah ada'); continue
    biaya = tok = 0; bag = []
    for k in range(0, len(teks), B):
        f = os.path.join(V, f'_{nm}_{k:05d}.npy')
        if os.path.exists(f): bag.append(np.load(f)); continue
        for coba in range(5):
            try: r = requests.post('https://openrouter.ai/api/v1/embeddings', headers={'Authorization': 'Bearer ' + os.environ['OPENROUTER_API_KEY']}, json={'model': model, 'input': teks[k:k + B]}, timeout=180)
            except requests.RequestException as x: print('jaringan', type(x).__name__); time.sleep(5 * (coba + 1)); continue
            if r.status_code in (401, 402, 403): print('DITOLAK', nm, r.status_code, r.text[:200]); sys.exit(2)
            j = r.json() if r.ok else {}
            if j.get('data'): break
            print('ulang', nm, k, r.status_code, r.text[:150]); time.sleep(5 * (coba + 1))
        else: print('GAGAL', nm, k); sys.exit(3)
        z = sorted(j['data'], key=lambda x: x['index']); a = np.array([x['embedding'] for x in z], dtype=np.float32); assert len(a) == len(teks[k:k + B])
        np.save(f, a); bag.append(a); u = j.get('usage', {}); tok += u.get('prompt_tokens', 0); biaya += u.get('cost') or 0
    X = np.vstack(bag); assert len(X) == len(d) and np.isfinite(X).all()
    np.savez_compressed(akhir, EID=np.array(d.EID.tolist(), dtype='U40'), X=X, sidik=np.array([hashlib.sha1(t.encode()).hexdigest() for t in teks])); [os.remove(os.path.join(V, f)) for f in os.listdir(V) if f.startswith('_' + nm)]
    print(nm, X.shape, 'token', tok, 'biaya USD', round(biaya, 4), flush=True)
