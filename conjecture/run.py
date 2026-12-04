import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
DATA = os.path.join(HERE, '..', 'data'); os.makedirs(DATA, exist_ok=True); os.chdir(DATA)
import json, sys, time, numpy as np
from scipy.stats import binom

from solver import commit_at, dp_vec

PS = [0.68, 0.84, 0.92, 0.96, 0.98, 0.99, 0.995, 0.999, 0.9995, 0.9999]
LMAX = 6.0
out = {}
for p in PS:
    t0 = time.time(); e = 1 - p
    nmax = int(np.floor(LMAX / e + 1e-9)); T = int(round(20 / e))
    R = dp_vec(nmax, T, p)
    # every n for small n; otherwise about 120 points spread evenly in lambda
    ns = sorted(set(list(range(1, min(nmax, 60) + 1)) + [int(round(x)) for x in np.linspace(1, nmax, 120)]))
    C = commit_at(ns, p)
    out[str(p)] = [[n * e, R[n] / C[n]] for n in ns]
    json.dump(out, open('shares.json', 'w'))
    print(f'p={p} n={nmax} T={T} {time.time() - t0:.1f}s', flush=True)
print('done')
