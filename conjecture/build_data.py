"""Builds the four data files for the analysis page from the solver output.
Solver: core.py (dp_vec = vectorized Proposition 5 recursion, commit_at = commitment benchmark C(n)).
Runs: run.py for p = 0.68 ... 0.9995 (horizon 20/(1-p)); sweep2.py for p = 0.9997 (20/(1-p)) and 0.9998 (30/(1-p))."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
DATA = os.path.join(HERE, '..', 'data'); os.makedirs(DATA, exist_ok=True); os.chdir(DATA)

import json, numpy as np
from scipy.optimize import curve_fit
SELF, CORE = open(__file__).read(), open(os.path.join(HERE, 'solver.py')).read()
d = json.load(open('shares.json')); d.pop('0.9999', None)
d['0.9997'] = json.load(open('s9997_20.json')); d['0.9998'] = json.load(open('s9998_30.json'))
P = sorted(float(k) for k in d); cur = {p: np.array(d[str(p)]) for p in P}
gold = lambda l, b=2/3: 1 - np.exp(-b * l)
at = lambda p, x: float(np.interp(x, cur[p][:, 0], cur[p][:, 1]))
G = np.round(np.arange(0.05, 5.9001, 0.05), 2)
near = [0.995, 0.999, 0.9995, 0.9997, 0.9998]; E = np.array([1 - p for p in near])
M = np.vstack([np.ones_like(E), E, E ** 2]).T
LA = np.array([np.linalg.lstsq(M, [at(p, x) for p in near], rcond=None)[0][:2] for x in G]); L, A = LA[:, 0], LA[:, 1]
meta = lambda extra: [{'label': 'build_data.py', 'value': SELF, 'type': 'code', 'lang': 'python'},
                      {'label': 'core.py (solver)', 'value': CORE, 'type': 'code', 'lang': 'python'}] + extra
def dump(name, rows, extra):
    json.dump({'rows': rows, 'meta': meta(extra)}, open(f'data_{name}.json', 'w'))
# 1 curves
rows = []
for p in P:
    for l, s in cur[p]:
        if l <= 6.0001: rows.append({'p': p, 'lambda': round(float(l), 5), 'share': round(float(s), 5)})
dump('curves', rows, [{'label': 'Horizon', 'value': '20/(1-p) steps; 30/(1-p) for p = 0.9998'}])
# 2 limit
rows = [{'lambda': float(x), 'limit': round(float(l), 5), 'gold': round(float(gold(x)), 5),
         'diff': round(float(l - gold(x)), 5), 'slope_a': round(float(a), 3)} for x, l, a in zip(G, L, A)]
dump('limit', rows, [{'label': 'Method', 'value': 'At each lambda, share = limit + a(1-p) + b(1-p)^2 fitted to p = 0.995, 0.999, 0.9995, 0.9997, 0.9998'}])
# 3 gaps by p
rows = []
for p in P:
    l, s = cur[p].T; m = (l >= 1) & (l <= 4)
    rows.append({'p': p, 'one_minus_p': round(1 - p, 6), 'max_gap_1_4': round(float(np.abs(s - gold(l))[m].max()), 5),
                 'gap_05': round(at(p, 0.5) - gold(0.5), 5), 'gap_1': round(at(p, 1) - gold(1), 5),
                 'gap_2': round(at(p, 2) - gold(2), 5), 'gap_4': round(at(p, 4) - gold(4), 5)})
dump('gaps', rows, [])
# 4 fitted formulas on lambda in [0.25, 5.9]
m = G >= 0.25
(b1,), _ = curve_fit(lambda l, b: gold(l, b), G[m], L[m], p0=[0.67])
f2 = lambda l, b, c: 1 - np.exp(-b * l - c * l ** 2)
(b2, c2), _ = curve_fit(f2, G[m], L[m], p0=[0.67, 0])
err = lambda y: round(float(np.abs(L[m] - y).max()), 5)
rows = [{'model': 'gold', 'formula': '1 - exp(-2λ/3)', 'b': round(2 / 3, 4), 'c': 0.0, 'max_err': err(gold(G[m]))},
        {'model': 'best_b', 'formula': '1 - exp(-bλ), b refit', 'b': round(float(b1), 4), 'c': 0.0, 'max_err': err(gold(G[m], b1))},
        {'model': 'quad', 'formula': '1 - exp(-bλ - cλ²)', 'b': round(float(b2), 4), 'c': round(float(c2), 5), 'max_err': err(f2(G[m], b2, c2))}]
dump('fits', rows, [{'label': 'Fit range', 'value': 'lambda from 0.25 to 5.9 (below 0.25 the extrapolation is unreliable)'}])
for n in ('curves', 'limit', 'gaps', 'fits'):
    import os; print(n, os.path.getsize(f'data_{n}.json'))
print(rows)
