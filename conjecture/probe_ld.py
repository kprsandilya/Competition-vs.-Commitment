import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
DATA = os.path.join(HERE, '..', 'data'); os.makedirs(DATA, exist_ok=True); os.chdir(DATA)
import sys, time, numpy as np
from solver_longdouble import dp_vec, commit_at
p = float(sys.argv[1]); mult = float(sys.argv[2]); e = 1 - p
n = int(round(1 / e)); h = n // 2
t = time.time(); R = dp_vec(n, int(mult / e), p); C = commit_at([h, n], p)
print(p, mult, f'{time.time()-t:.0f}s', 'lam0.5', round(R[h] / C[h], 4), 'lam1', round(R[n] / C[n], 4), flush=True)
