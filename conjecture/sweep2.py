import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
DATA = os.path.join(HERE, '..', 'data'); os.makedirs(DATA, exist_ok=True); os.chdir(DATA)
import sys, json, time, numpy as np
from solver import dp_vec, commit_at
p, mult, out = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
e = 1 - p; nmax = int(np.floor(6 / e + 1e-6)); t = time.time()
R = dp_vec(nmax, int(round(mult / e)), p)
ns = sorted(set(list(range(1, 61)) + [int(round(x)) for x in np.linspace(1, nmax, 241)]))
C = commit_at(ns, p)
json.dump([[n * e, float(R[n] / C[n])] for n in ns], open(out, 'w'))
print(p, mult, f'{time.time()-t:.0f}s', flush=True)
