"""Monte Carlo check of Step 2: simulate the equilibrium allocation with actual valuation draws.

Each run draws n valuations. At each step the seller's upper bound u is the last cutoff (no sale) or the
winner's valuation (sale); it posts cutoff c(m, tau) * u, and the highest remaining bidder buys if above it.
Revenue is computed from the allocation by revenue equivalence: sum over sales of p^(t-1) (2 v - 1).
"""
import numpy as np
from step2 import dp


def simulate(n, T, p, runs=200_000, seed=0):
    R, cuts = dp(n, T, p, return_cutoffs=True)
    rng = np.random.default_rng(seed)
    v = rng.random((runs, n))
    alive = np.ones((runs, n), bool)
    u = np.ones(runs); m = np.full(runs, n); rev = np.zeros(runs)
    for t in range(1, T + 1):
        tau = T - t + 1
        c = cuts[tau - 1][m] * u
        top = np.where(alive, v, -1.0)
        i = top.argmax(1); vmax = top[np.arange(runs), i]
        sale = (m > 0) & (vmax >= c)
        rev[sale] += p ** (t - 1) * (2 * vmax[sale] - 1)
        alive[np.flatnonzero(sale), i[sale]] = False
        u = np.where(sale, vmax, c); m = m - sale
    return float(R[n]), float(rev.mean()), float(rev.std() / np.sqrt(runs))


if __name__ == '__main__':
    for n, T, p in [(1, 10, 0.8), (3, 30, 0.9), (5, 40, 0.9)]:
        exact, mc, se = simulate(n, T, p)
        print(f'n={n} T={T} p={p}: dynamic program {exact:.4f}, simulation {mc:.4f} +/- {se:.4f}, '
              f'difference {100 * abs(mc - exact) / exact:.2f}%')
