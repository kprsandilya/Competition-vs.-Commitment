"""Recompute every number in the paper's tables and figures and compare with the printed values.
Run from the repository root:  python scripts/reproduce_paper.py
Exits with status 1 if any value differs from the paper by more than its rounding (0.0015)."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))
import numpy as np
import step1, step2
from commitment import commit_revenue

TOL, failures, checked = 0.0015, [], 0
# Fractional numbers of bidders (e.g. p = 0.8, lambda = 0.5 is 2.5 bidders) are interpolated, as the table caption says.
KNOWN = set()


def check(label, got, want, tol=TOL):
    global checked
    checked += 1
    ok = abs(got - want) <= tol
    tag = 'ok ' if ok else ('ERRATUM' if label in KNOWN else 'BAD')
    if not ok and label not in KNOWN:
        failures.append(label)
    print(f'  {tag:<7} {label:<44} paper {want:<7} computed {got:.4f}')


print('Commitment benchmark')
check('C(1,T) = 1/4', commit_revenue(1, 7, 0.9), 0.25, 1e-12)

print('Step 1, Figure 1 (unlimited horizon)')
fig1 = {0.1: 0.974, 0.3: 0.911, 0.5: 0.828, 0.7: 0.708, 0.8: 0.618, 0.9: 0.481, 0.95: 0.365, 0.99: 0.182}
for p, want in fig1.items():
    check(f'share at p = {p}', step1.share(p, 20000), want)

print('Step 1, Table (worst case by horizon)')
for T, (ws, wp) in {2: (0.889, 0.67), 3: (0.819, 0.73), 5: (0.729, 0.80), 10: (0.608, 0.88)}.items():
    s, p = step1.worst_case(T, 1000)
    check(f'T = {T}: worst share', s, ws); check(f'T = {T}: at p', p, wp, 0.006)
check('T = 2 minimum is 8/9 at p = 2/3', step1.share(2 / 3, 2), 8 / 9, 1e-12)
check('p = 0.5 floor is 2*sqrt(2) - 2', step1.share_unlimited(0.5), 2 * math.sqrt(2) - 2, 1e-12)

print('Step 2, Table (share by lambda = n(1-p), unlimited horizon)')
paper = {0.8: [0.657, 0.720, 0.826, 0.901, 0.946], 0.9: [0.551, 0.638, 0.785, 0.883, 0.938],
         0.95: [0.465, 0.577, 0.762, 0.873, 0.934], 0.98: [0.382, 0.528, 0.746, 0.867, 0.931],
         0.99: [0.341, 0.508, 0.741, 0.866, 0.930], 0.995: [0.315, 0.498, 0.738, 0.865, 0.930]}
LAM = [0.5, 1, 2, 3, 4]
S = {}
for p, row in paper.items():
    T = step2.long_horizon(p); nmax = int(math.ceil(4 / (1 - p))) + 1
    R = step2.dp(nmax, T, p)
    sh = {n: R[n] / commit_revenue(n, T, p) for n in range(1, nmax + 1)}
    S[p] = []
    for lam, want in zip(LAM, row):
        x = lam / (1 - p); lo = int(math.floor(x + 1e-9)); hi = lo + 1
        got = sh[lo] if abs(x - lo) < 1e-9 else sh[lo] + (sh[hi] - sh[lo]) * (x - lo)   # interpolate in n
        S[p].append(got)
        check(f'p = {p}, lambda = {lam}', got, want)
for lam, s99, s995, want in zip(LAM, S[0.99], S[0.995], [0.289, 0.487, 0.736, 0.864, 0.929]):
    check(f'extrapolated limit 2S(.995)-S(.99), lambda = {lam}', 2 * s995 - s99, want)

print('Step 2, scarcity example')
check('10 bidders, p = 0.9, long horizon', step2.share(10, 200, 0.9), 0.638)
check('10 bidders, p = 0.9, 5 items (poster: 97%)', step2.share(10, 5, 0.9), 0.97, 0.005)

print('Step 2, explicit clock equilibrium for n = T = 2')
from clock_n2 import check as clock_check
for p in (0.5, 0.9):
    r = clock_check(p, grid=150)
    check(f'p = {p}: clock revenue vs dynamic program', r['R_clock'], r['R_dp'], 1e-6)
    check(f'p = {p}: largest gain from any deviation', r['max_gain'], 0.0, 1e-6)
r = clock_check(0.9, grid=50)
check('p = 0.9: scheduled price at the cutoff', r['b_c'], 0.467, 0.0006)
check('p = 0.9: lowest scheduled price', r['b_min'], 0.460, 0.0006)

print(f'\n{checked} values checked, {len(failures)} unexplained differences (known errata: {len(KNOWN)})')
sys.exit(1 if failures else 0)
