import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
DATA = os.path.join(HERE, '..', 'data'); os.makedirs(DATA, exist_ok=True); os.chdir(DATA)
import json, numpy as np
from scipy.optimize import curve_fit
d = json.load(open('shares.json')); d.pop('0.9999', None)
d['0.9997'] = json.load(open('s9997_20.json')); d['0.9998'] = json.load(open('s9998_30.json'))
a30 = np.array(json.load(open('s9998_20.json')))
a20 = np.array(d['0.9998'])
print('0.9998 horizon 20x vs 30x, max diff over all lambda:', np.abs(a20[:,1] - a30[:,1]).max())
P = sorted(float(k) for k in d)
curves = {p: np.array(d[str(p)]) for p in P}
fit = lambda l, b=2/3: 1 - np.exp(-b * l)
G = np.round(np.arange(0.05, 5.9001, 0.05), 2)
at = lambda p, x: np.interp(x, curves[p][:,0], curves[p][:,1], left=np.nan, right=np.nan)
# monotone in p at every lambda?
for x in (0.5, 1, 2, 4):
    v = [at(p, x) for p in P]; print('lam', x, 'decreasing in p:', all(np.diff(v) <= 1e-6))
near = [0.995, 0.999, 0.9995, 0.9997, 0.9998]
E = np.array([1 - p for p in near])
M = np.vstack([np.ones_like(E), E, E**2]).T
L, A = [], []
for x in G:
    c = np.linalg.lstsq(M, np.array([at(p, x) for p in near]), rcond=None)[0]; L.append(c[0]); A.append(c[1])
L, A = np.array(L), np.array(A)
rich = np.array([(at(0.9998, x) * 0.0005 - at(0.9995, x) * 0.0002) / 0.0003 for x in G])
print('limit: quadratic fit vs 2-point linear extrapolation, max diff', np.nanmax(np.abs(L - rich)).round(5))
err = L - fit(G); m14 = (G >= 1) & (G <= 4)
print('max |limit - gold|: [1,4]', np.abs(err[m14]).max().round(4), ' [0.05,6]', np.abs(err).max().round(4),
      ' at lam', G[np.argmax(np.abs(err))])
(b1,), _ = curve_fit(lambda l, b: fit(l, b), G, L, p0=[0.67])
print('best b:', round(b1, 4), 'max err', np.abs(L - fit(G, b1)).max().round(4))
f2 = lambda l, b, c: 1 - np.exp(-b * l - c * l**2)
(b2, c2), _ = curve_fit(f2, G, L, p0=[0.67, 0])
print('1-exp(-bl-cl^2):', round(b2, 4), round(c2, 5), 'max err', np.abs(L - f2(G, b2, c2)).max().round(5))
print('slope near 0, L/lam:', [(x, round(v / x, 3)) for x, v in zip(G[:4], L[:4])])
print('lost revenue ratio per unit lambda (1-L(x+1))/(1-L(x)):', [round((1-L[np.argmin(abs(G-x-1))])/(1-L[np.argmin(abs(G-x))]),3) for x in (1,2,3,4,5)])
print('\nlam  limit  gold   diff    a(lam)')
for x in (0.25, 0.5, 1, 1.5, 2, 3, 4, 5, 6):
    i = int(np.argmin(np.abs(G - x)))
    print(f'{x:<4} {L[i]:.4f} {fit(x):.4f} {L[i]-fit(x):+.4f}  {A[i]:6.2f}')
print('\np       |S-gold| max over [1,4]   lam=0.5   lam=1    lam=2    lam=4')
rows = []
for p in P:
    l, s = curves[p].T; m = (l >= 1) & (l <= 4)
    r = [float(np.abs(s - fit(l))[m].max())] + [float(at(p, x) - fit(x)) for x in (0.5, 1, 2, 4)]
    rows.append([p] + r)
    print(f'{p:<7} {r[0]:.4f}                  ' + '  '.join(f'{v:+.4f}' for v in r[1:]))
json.dump({'P': P, 'curves': {str(p): curves[p].tolist() for p in P}, 'G': G.tolist(), 'L': L.tolist(),
           'A': A.tolist(), 'b1': b1, 'b2': b2, 'c2': c2, 'rows': rows}, open('results.json', 'w'))
