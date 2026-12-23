"""Kinerja publikasi: keluaran tahunan, pertumbuhan, sumber, negara, kolaborasi."""
from umum import *
import collections, itertools, statsmodels.api as sm
def wilson(k, n):
    z = 1.959964; p = k / n; c = (p + z * z / 2 / n) / (1 + z * z / n); h = z * ((p * (1 - p) / n + z * z / 4 / n / n) ** .5) / (1 + z * z / n); return round(100 * p, 1), round(100 * (c - h), 1), round(100 * (c + h), 1)
d = muat(); d['cit'] = pd.to_numeric(d['Cited by'], errors='coerce').fillna(0)
BAKU = {'Türkiye': 'Turkey', 'P.R. China': 'China', 'Hong Kong': 'China', 'Macao': 'China', 'Macau': 'China', 'Viet Nam': 'Vietnam'}
kan = d.Affiliations.str.split(';').explode().str.split(',').str[-1].str.strip(); vc = kan.value_counts()
BUKAN = re.compile(r'\d|University|Ministry|Academy|School|Institute|Department|Center|Centre|Laborator|College|Co\.|Ltd|&|^$|Faculty|Research')
def neg(a):
    s = set()
    for x in a.split(';'):
        n = x.split(',')[-1].strip()
        if n and not BUKAN.search(n): s.add(BAKU.get(n, n))
    return sorted(s)
d['neg'] = d.Affiliations.map(neg); print('negara dikenali', sorted({x for s in d.neg for x in s})); print('tanpa negara', (d.neg.str.len() == 0).sum())
th = d.groupby(['th', 'trad']).size().unstack(fill_value=0); th['total'] = th.sum(axis=1); th['tanpa_B1'] = d[~d.B1].groupby('th').size(); th.to_csv(os.path.join(H, 'tahunan.csv')); print(th.to_string())
for nm, s in [('total', th.total), ('tanpa_B1', th.tanpa_B1)] + [(t, th[t]) for t in ('A', 'B', 'OCC', 'REM')]:
    s = s[s.index <= 2025]; m = sm.GLM(s.values, sm.add_constant(s.index.values - 2000.), family=sm.families.NegativeBinomial(alpha=max(1e-6, .05))).fit(cov_type='HC1'); b, (lo, hi) = m.params[1], m.conf_int()[1]
    print(f'tumbuh {nm}: {100*(np.exp(b)-1):.1f}%/th (IK95 {100*(np.exp(lo)-1):.1f}-{100*(np.exp(hi)-1):.1f})')
src = d.groupby('Source title').agg(n=('EID', 'size'), sitasi=('cit', 'sum'), A=('trad', lambda x: (x == 'A').sum()), B=('trad', lambda x: (x == 'B').sum())).sort_values('n', ascending=False); src.to_csv(os.path.join(H, 'sumber.csv')); print(len(src)); print(src.head(15).to_string())
v = d[d.neg.str.len() > 0]; c = collections.Counter(x for s in v.neg for x in s); mcp = collections.Counter(x for s in v.neg if len(s) > 1 for x in s)
br = []
for x, n in c.most_common():
    q = v[v.neg.map(lambda s: x in s)]; br.append(dict(negara=x, n=n, persen=round(100 * n / len(v), 1), MCP=mcp[x], MCP_persen=wilson(mcp[x], n)[0], MCP_bawah=wilson(mcp[x], n)[1], MCP_atas=wilson(mcp[x], n)[2], median_sitasi=q.cit.median(), A=int((q.trad == 'A').sum()), B=int((q.trad == 'B').sum()), AQ=int((q.matriks == 'AQ').sum()), LA=int((q.matriks == 'LA').sum())))
n = pd.DataFrame(br); n.to_csv(os.path.join(H, 'negara.csv'), index=False); print(len(n)); print(n.head(20).to_string()); print(n[n.negara.isin(['Indonesia', 'Vietnam', 'Thailand', 'Malaysia', 'Philippines'])].to_string())
m = (v.neg.str.len() > 1).sum(); print('MCP total', m, len(v), wilson(m, len(v)))
for p, q in ((2000, 2012), (2013, 2019), (2020, 2026)): s = v[v.th.between(p, q)]; k = (s.neg.str.len() > 1).sum(); print(p, q, len(s), wilson(k, len(s)))
P = collections.Counter(pp for s in v.neg for pp in itertools.combinations(s, 2)); pd.DataFrame([(a, b, w) for (a, b), w in P.most_common()], columns=['a', 'b', 'n']).to_csv(os.path.join(H, 'pasangan_negara.csv'), index=False); print(P.most_common(12))
print(d.nlargest(10, 'cit')[['cit', 'th', 'trad', 'Title']].to_string())
