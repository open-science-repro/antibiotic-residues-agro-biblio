"""Empat gambar naskah dari berkas hasil. Keluaran: TIFF 600 dpi RGB (LZW) + PNG pratinjau, metadata hanya DateTime WIB."""
from umum import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, statsmodels.api as sm, math
from matplotlib.patches import Rectangle
from PIL import Image, TiffImagePlugin, PngImagePlugin; from datetime import datetime, timezone, timedelta
plt.rcParams.update({'font.family': 'Arial', 'font.size': 8.5, 'axes.linewidth': .7, 'xtick.major.width': .7, 'ytick.major.width': .7, 'axes.spines.top': False, 'axes.spines.right': False, 'mathtext.default': 'regular'})
G = os.path.join(DASAR, '05_naskah', 'gambar'); W = {'A': '#1E5673', 'B': '#B24A2C', 'OCC': '#8B8F92', 'REM': '#5E8257'}; INK = '#222222'
NM = {'A': 'Determination and compliance', 'B': 'Resistance', 'OCC': 'Occurrence and fate', 'REM': 'Removal'}
def simpan(f, n):
    f.canvas.draw(); p = os.path.join(G, '_t.png'); f.savefig(p, dpi=600, facecolor='white'); plt.close(f); im = Image.open(p).convert('RGB'); im.load(); os.remove(p)
    bersih = Image.frombytes('RGB', im.size, im.tobytes()); w = datetime.now(timezone(timedelta(hours=7))).strftime('%Y:%m:%d %H:%M:%S'); t = TiffImagePlugin.ImageFileDirectory_v2(); t[306] = w
    bersih.save(os.path.join(G, n + '.tif'), dpi=(600, 600), tiffinfo=t); k = bersih.resize((im.width // 3, im.height // 3), Image.LANCZOS); k.save(os.path.join(G, n + '.png'), dpi=(200, 200)); print(n, im.size)
C = 1 / 2.54
def alur():
    a = json.load(open(os.path.join(K, 'alur_prisma.json'))); e = a['dikeluarkan_per_kode']; f = plt.figure(figsize=(15 * C, 12.2 * C)); x = f.add_axes([0, 0, 1, 1]); x.set_xlim(0, 170); x.set_ylim(0, 122); x.axis('off')
    def kotak(l, b, w, h, t, **k): x.add_patch(Rectangle((l, b), w, h, fill=False, ec=INK, lw=.8)); x.text(l + 3, b + h / 2, t, va='center', ha='left', linespacing=1.45, color=INK, **k)
    def panah(p, q): x.annotate('', q, p, arrowprops=dict(arrowstyle='-|>', lw=.8, color=INK, shrinkA=0, shrinkB=0, mutation_scale=8))
    kotak(20, 104, 66, 14, f"Records identified in Scopus\n(2 December 2026): n = {a['rekaman_teridentifikasi']:,}")
    kotak(94, 104, 74, 14, f"Removed before screening\nDuplicates: n = 0; retracted: n = 0")
    kotak(20, 72, 66, 14, f"Titles and abstracts screened:\nn = {a['disaring_judul_abstrak']:,}")
    nm = {'E1': 'Pathogen characterization only', 'E2': 'Treatment efficacy only', 'E3': 'Non-production test organism', 'E4': 'Not an antibacterial antibiotic', 'E5': 'Not a production matrix', 'E6': 'Other pollutant as sole driver', 'E7': 'Production waste as raw material only'}
    kotak(94, 52, 74, 46, f"Records excluded: n = {a['dikeluarkan_skrining']}\n" + '\n'.join(f'{v}: {e[k]}' for k, v in nm.items()))
    j = a['korpus_final_jenis_dokumen']; kotak(20, 40, 66, 18, f"Corpus for all bibliometric analyses:\nn = {a['korpus_final']:,}\n({j['Article']:,} articles, {j['Review']} reviews)")
    kotak(20, 8, 66, 18, 'Core studies selected for full-text\ncontent analysis: n = 25')
    for p, q in (((53, 104), (53, 86)), ((53, 72), (53, 58)), ((53, 40), (53, 26)), ((86, 111), (94, 111)), ((86, 79), (94, 79))): panah(p, q)
    for y, h, t in ((104, 14, 'Identification'), (40, 46, 'Screening'), (8, 18, 'Content analysis')): x.plot([13, 13], [y, y + h], color=INK, lw=1.6); x.text(8, y + h / 2, t, rotation=90, va='center', ha='center', color=INK, fontsize=8)
    simpan(f, 'Figure_1')
def tumbuh():
    t = pd.read_csv(os.path.join(H, 'tahunan.csv')).set_index('th'); f, ax = plt.subplots(1, 4, figsize=(15 * C, 7.6 * C), sharey=True); f.subplots_adjust(.09, .17, .99, .80, wspace=.12)
    for x, g in zip(ax, ('A', 'OCC', 'B', 'REM')):
        s = t[g]; q = s[s.index <= 2025]; m = sm.GLM(q.values, sm.add_constant(q.index.values - 2000.), family=sm.families.NegativeBinomial(alpha=.05)).fit(cov_type='HC1'); u = np.linspace(2000, 2025, 101); r = m.get_prediction(sm.add_constant(u - 2000.)).summary_frame()
        x.fill_between(u, r.mean_ci_lower, r.mean_ci_upper, color=W[g], alpha=.16, lw=0); x.plot(u, r['mean'], color=W[g], lw=1.5); n0 = q[q > 0]; x.scatter(n0.index, n0, s=11, color=W[g], lw=0, zorder=3); x.scatter([2026], [s[2026]], s=14, facecolor='white', edgecolor=W[g], lw=.9, zorder=3)
        z = q[q == 0]; x.scatter(z.index, [.62] * len(z), marker='|', s=18, color=W[g], lw=.8, clip_on=False)
        b, (lo, hi) = m.params[1], m.conf_int()[1]; nama = {'A': 'Determination\nand compliance'}.get(g, NM[g])
        x.text(0, 1.04, f'{nama}', transform=x.transAxes, va='bottom', ha='left', color=W[g], weight='bold', fontsize=8.5); x.text(.04, .97, f'n = {s.sum()}\n{100*(np.exp(b)-1):.1f}% per year\n({100*(np.exp(lo)-1):.1f} to {100*(np.exp(hi)-1):.1f})', transform=x.transAxes, va='top', fontsize=8, color=INK)
        print(g, round(100*(np.exp(b)-1),1), round(100*(np.exp(lo)-1),1), round(100*(np.exp(hi)-1),1))
        x.set_yscale('log'); x.set_ylim(.6, 260); x.set_yticks([1, 3, 10, 30, 100]); x.set_yticklabels(['1', '3', '10', '30', '100']); x.minorticks_off(); x.set_xticks([2000, 2010, 2020]); x.set_xlim(1999, 2027.5)
    ax[0].set_ylabel('Documents per year (log scale)'); f.text(.53, .02, 'Publication year', ha='center'); simpan(f, 'Figure_2')
def oe():
    r = pd.concat([pd.read_csv(os.path.join(H, x)) for x in ('uji_sitasi_antartradisi.csv', 'uji_sitasi_tambahan.csv', 'uji_sitasi_posthoc.csv')]); ak = {(a, m, d): z for a, m, d, *z in r[['analisis', 'model', 'arah', 'teramati', 'harapan', 'OE', 'IK95_bawah', 'IK95_atas']].itertuples(index=False)}
    AB = 'A<->B'
    blok = [('Between the two literatures: specified in the plan', W['B'], 'o', [('Citation counts and time held (M1)', 'utama', 'M1', AB), ('Cited matrix also held (M2)', 'utama', 'M2', AB), ('Determination citing resistance', 'utama', 'M2', 'A->B'), ('Resistance citing determination', 'utama', 'M2', 'B->A'), ('Reviews removed', 'tanpa_review', 'M2', AB), ('Resistance studies without antibiotic data removed', 'tanpa_B1', 'M2', AB), ('Scopus and OpenAlex links combined', 'tautan_Scopus+OpenAlex', 'M2', AB), ('Citing documents 2016 to 2026', 'pengutip_2016_2026', 'M2', AB), ('Groups defined from titles only', 'kutub_dari_judul_saja', 'M2', AB), ('Aquaculture documents only', 'hanya_akuakultur', 'M1', AB), ('Soil, crop and manure documents only', 'hanya_tanah_tanaman_pupuk', 'M1', AB)]),
            ('Between the two literatures: added to the plan', W['B'], 'w', [('Labeling error simulated', 'simulasi', None, AB), ('Cited five-year period also held (M3)', 'M3_A_B', None, AB), ('Citing documents 2000 to 2015', 'pengutip_2000_2015', 'M2', AB), ('Resistance studies naming an antibiotic', 'B_resistansi+antibiotik', 'M2', AB), ('Resistance studies naming none', 'B_resistansi_saja', 'M2', AB)]),
            ('Other pairs of literatures: added to the plan', '#6F7376', 'w', [('Occurrence and removal', 'pasangan_OCC_REM', 'M2', AB), ('Determination and occurrence', 'pasangan_A_OCC', 'M2', AB), ('Removal and resistance', 'pasangan_REM_B', 'M2', AB), ('Occurrence and resistance', 'pasangan_OCC_B', 'M2', AB), ('Determination and removal', 'pasangan_A_REM', 'M2', AB)])]
    n = sum(len(b[3]) + 1.35 for b in blok); f = plt.figure(figsize=(15 * C, 14.6 * C)); x = f.add_axes([.405, .085, .275, .875]); y = 0
    x.axvline(1, color=INK, lw=.8); x.axvline(.65, color=INK, lw=.7, ls=(0, (3, 2)))
    T = x.get_yaxis_transform()
    for jd, w, isi, br in blok:
        x.text(-1.45, y, jd, transform=T, weight='bold', fontsize=8.5, va='center'); y -= 1
        for lab, a, m, dr in br:
            if a == 'simulasi':
                z = json.load(open(os.path.join(DASAR, '03_analisis', 'hasil_label_AB', 'validasi_label.json')))['OE_simulasi']; v = z['median']; lo, hi = z['IK95']
                x.plot([lo, hi], [y, y], color=w, lw=1.3, solid_capstyle='butt'); x.scatter([v], [y], s=20, marker='D', color='white', edgecolor=w, lw=1.1, zorder=3); x.text(-1.415, y, lab, transform=T, va='center', fontsize=8); x.text(1.56, y, f'{v:.2f} ({lo:.2f}–{hi:.2f})', transform=T, va='center', fontsize=8); y -= 1; continue
            key = [k for k in ak if k[0] == a and k[2] == dr and (m is None or k[1] == m)]; assert len(key) == 1, (a, key); o, h, v, lo, hi = ak[key[0]]
            x.plot([lo, hi], [y, y], color=w, lw=1.3, solid_capstyle='butt'); x.scatter([v], [y], s=20, color=w if isi == 'o' else 'white', edgecolor=w, lw=1.1, zorder=3)
            x.text(-1.415, y, lab, transform=T, va='center', fontsize=8); x.text(1.05, y, f'{o:,.0f} / {h:,.0f}', transform=T, va='center', fontsize=8); x.text(1.56, y, f'{v:.2f} ({lo:.2f}–{hi:.2f})', transform=T, va='center', fontsize=8); y -= 1
        y -= .35
    x.set_ylim(y + .6, 1.75); x.set_xlim(0, 1.1); x.set_yticks([]); x.spines['left'].set_visible(False); x.set_xticks([0, .25, .5, .75, 1]); x.set_xlabel('Observed / expected citation links')
    x.text(1.05, 1.2, 'Links', transform=T, fontsize=8, style='italic', va='center'); x.text(1.56, 1.2, 'O/E (95% CI)', transform=T, fontsize=8, style='italic', va='center'); x.text(.65, 1.2, 'criterion', ha='center', va='center', fontsize=8, style='italic', backgroundcolor='white'); x.text(1, 1.2, 'chance', ha='center', va='center', fontsize=8, style='italic', backgroundcolor='white')
    simpan(f, 'Figure_3')
def jalur():
    j = pd.read_csv(os.path.join(H, 'jalur_utama.csv')); w = pd.read_csv(os.path.join(H, 'spc_tautan.csv'), dtype=str); E = set(zip(w['from'], w['to'])); kol = [('tradisi_A', 'Determination and\ncompliance literature', 'aquaculture'), ('utama', 'Whole corpus', 'soil, crops or manure'), ('tradisi_B', 'Resistance literature', 'soil, crops or manure')]; S = {}
    for k, *_ in kol:
        s = j[(j.korpus == k) & (j.jalur == 'global')]; th = dict(zip(s.EID, s.th)); N = set(s.EID); out = {a: [b for b in N if (a, b) in E] for a in N}
        # urutan lintasan: lintasan sederhana terpanjang di dalam simpul jalur
        from functools import lru_cache
        @lru_cache(None)
        def pj(a): return max(((1 + pj(b)[0], (a,) + pj(b)[1]) for b in out[a]), default=(1, (a,)))
        p = max((pj(a) for a in N), key=lambda z: z[0]); assert p[0] == len(N), (k, p[0], len(N)); S[k] = (list(p[1]), s.set_index('EID'))
    thn = range(2002, 2027); mk = {y: max(max(sum(v.th[i] == y for i in o) for o, v in S.values()), .55) for y in thn}; pos, c = {}, 0
    for y in thn: pos[y] = c; c += mk[y]
    f = plt.figure(figsize=(15 * C, 19 * C)); x = f.add_axes([.06, .015, .93, .89]); x.set_xlim(0, 100); x.set_ylim(c + .3, -.7); x.axis('off')
    for y in thn:
        if (y - 2002) % 2 == 0: x.add_patch(Rectangle((0, pos[y] - .5), 100, mk[y], color='#F3F3F1', lw=0, zorder=0))
        if any((v.th == y).any() for _, v in S.values()): x.text(-1, pos[y] + (mk[y] - 1) / 2, str(y), ha='right', va='center', fontsize=8, color='#555555')
    X = {'tradisi_A': 4, 'utama': 36, 'tradisi_B': 69}; XY = {}
    for k, jd, sub in kol:
        o, v = S[k]; ny = {}; P = []
        for i in o: y = v.th[i]; P.append((X[k], pos[y] + ny.get(y, 0))); ny[y] = ny.get(y, 0) + 1
        x.plot(*zip(*P), color='#55595C', lw=1, zorder=1)
        for i, (a, b) in zip(o, P):
            XY[k, i] = (a, b); x.scatter([a], [b], s=30, color=W[v.trad[i]], edgecolor='white', lw=.6, zorder=3); n = v.penulis1[i].strip(); x.text(a + 1.7, b, f'{n} {v.th[i]}', va='center', fontsize=8.2, color=INK)
        x.text(X[k] - 1, -2.2, jd, weight='bold', va='bottom', fontsize=8.8, linespacing=1.1); x.text(X[k] - 1, -1.4, f'{len(o)} documents,\n{sub}', va='center', fontsize=8)
    for i in S['utama'][0]:
        if ('tradisi_B', i) in XY: (a, b), (a2, b2) = XY['utama', i], XY['tradisi_B', i]; x.plot([a + 21, a2 - 1.3], [b, b2], color=W['B'], lw=.7, ls=(0, (2, 2)), zorder=1)
    hx = 5
    for g, dx in (('A', 34), ('OCC', 24), ('B', 16)): x.scatter([hx], [c + .1], s=30, color=W[g], clip_on=False); x.text(hx + 1.7, c + .1, NM[g], va='center', fontsize=8); hx += dx
    x.plot([hx, hx + 4], [c + .1] * 2, color=W['B'], lw=.8, ls=(0, (2, 2))); x.text(hx + 5, c + .1, 'same document', va='center', fontsize=8); simpan(f, 'Figure_4')
def batas():
    """Rasio batas ukur terhadap pembanding; jaringan dan air: titik; tanah dan pupuk: rentang Kd."""
    z = pd.read_csv(os.path.join(H, 'rq3_perbandingan.csv')); gol = [('Tetracyclines', ['tetracycline', 'oxytetracycline', 'chlortetracycline', 'doxycycline']), ('Fluoroquinolones', ['enrofloxacin', 'ciprofloxacin', 'norfloxacin']), ('Sulfonamides', ['sulfamethoxazole', 'sulfamethazine', 'sulfadiazine']), ('Macrolides', ['tylosin', 'erythromycin']), ('Others', ['trimethoprim', 'florfenicol', 'chloramphenicol'])]
    Y, y = {}, 0; f = plt.figure(figsize=(15 * C, 13.2 * C)); sb = []
    for g, L in gol:
        sb.append((g, y)); y += 1
        for s in L: e = .4 if s == 'tylosin' else 0; Y[s] = y + e; y += 1 + 2 * e
        y += .25
    pn = {'tissue': ('Fish and shrimp tissue\nagainst food limits', .165, W['A']), 'water': ('Water\nagainst selection', .452, W['B']), 'soil': ('Soil and manure\nagainst selection', .739, W['B'])}; cat = {}
    for k, (jd, l, w) in pn.items():
        x = f.add_axes([l, .125, .252, .775]); q = z[z.kel.isin(['soil', 'manure'] if k == 'soil' else [k])]; x.set_xscale('log'); x.set_xlim(7e-6, 1e3); x.set_ylim(y - .3, -.6); x.axvline(1, color=INK, lw=.9)
        for s, yy in Y.items():
            x.axhline(yy, color='#E4E4E1', lw=.6, zorder=0); m = q[q.senyawa == s]
            n = len(m); off = np.linspace(-.6, .6, n) if s == 'tylosin' and k == 'soil' else np.linspace(-.27, .27, n) if n > 1 else [0]
            for d_, r in zip(off, m.sort_values(['lapisan', 'hi'], ascending=[False, True]).itertuples()):
                isi = w if r.lapisan == 'utama' else 'white'
                if k == 'soil':
                    lo = max(r.lo, 1.3e-5); warna = w if r.kel == 'soil' else '#6F7376'; x.plot([lo, r.hi], [yy + d_] * 2, color=warna, lw=1.5 if r.lapisan == 'utama' else .8, solid_capstyle='butt', ls='-')
                    if r.lo < 1e-5: x.plot([1.3e-5], [yy + d_], marker='<', ms=3, color=warna, lw=0)
                    if r.med == r.med: x.plot([r.med], [yy + d_], marker='o', ms=3.4, mfc=warna if r.lapisan == 'utama' else 'white', mec=warna, mew=.8, lw=0)
                else: x.plot([r.hi], [yy + d_], marker='o' if r.kelas == 'terjangkau' else 'D', ms=4, mfc=isi, mec=w, mew=.9, lw=0)
            if n == 0: x.text(2.2e-5, yy, 'no comparison', va='center', fontsize=8, color='#777777', bbox=dict(fc='white', ec='none', pad=1))
        x.set_yticks([]); x.spines['left'].set_visible(False); x.minorticks_off(); x.set_xticks([1e-4, 1e-2, 1, 1e2]); x.set_xticklabels(['0.0001', '0.01', '1', '100']); x.set_title(jd, loc='left', fontsize=8.8, weight='bold', color=w, linespacing=1.15, pad=5)
        if k == 'tissue':
            T = x.get_yaxis_transform()
            for s, yy in Y.items(): x.text(-.03, yy, s.capitalize(), transform=T, ha='right', va='center', fontsize=8.3)
            for g, yy in sb: x.text(-.62, yy, g, transform=T, ha='left', va='center', fontsize=8.3, weight='bold')
    f.text(.58, .035, 'Measurement limit divided by benchmark (log scale); values above 1 fall short', ha='center', fontsize=8.5); simpan(f, 'Figure_5')
if __name__ == '__main__': alur(); tumbuh(); oe(); jalur(); batas()
