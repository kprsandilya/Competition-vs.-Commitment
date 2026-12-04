"""Commitment benchmark (Myerson's lemma with depreciation), valuations uniform on [0, 1].

Revenue = E[ sum_i sum_t p^(t-1) phi(v_i) x_it ],  phi(v) = 2v - 1.
The optimal committed mechanism runs the Version 2 matching on max(phi, 0) * p^(t-1).
With no departures it serves the highest remaining bidder with v >= 1/2 at each step, earning C(n, T).
"""
import numpy as np
from scipy.stats import binom
from full_info import matching_depreciating


def commit_revenue(n, T=None, p=1.0):
    """C(n, T) = sum_{t <= min(n,T)} p^(t-1) E[(2 X_(t) - 1)^+].
    Given K bidders above 1/2, 2v - 1 is uniform on [0, 1] for each, so the k-th highest has mean (K+1-k)/(K+1)."""
    T = n if T is None else T
    total = 0.0
    for K, prob in enumerate(binom.pmf(np.arange(n + 1), n, 0.5)):
        k = np.arange(1, min(K, T) + 1)
        total += prob * np.sum(p ** (k - 1) * (K + 1 - k) / (K + 1))
    return float(total)


def committed_schedule(v, d, p):
    """Optimal committed allocation for one valuation profile: matching on virtual values."""
    phi = [max(2 * x - 1, 0.0) for x in v]
    return matching_depreciating(phi, d, p)[1]


def discounted_allocation(i, v, d, p):
    sched = committed_schedule(v, d, p)
    return next((p ** (t - 1) for t, j in sched.items() if j == i), 0.0)


if __name__ == '__main__':
    print('C(1, T) =', commit_revenue(1, 5, 0.9), '(1/4 for any T and p)')
    p = 0.95
    print('C(2, 2) =', round(commit_revenue(2, 2, p), 6), ' closed form (5 + p)/12 =', round((5 + p) / 12, 6))
    rng = np.random.default_rng(1); bad = 0
    for _ in range(3000):                                # monotonicity: raising v_i never lowers i's allocation
        n = int(rng.integers(2, 7)); v = rng.random(n).tolist(); d = rng.integers(1, 6, n).tolist()
        p = float(rng.uniform(0.3, 1)); i = int(rng.integers(n))
        a0 = discounted_allocation(i, v, d, p)
        v2 = list(v); v2[i] = min(1.0, v[i] + float(rng.uniform(0, 0.5)))
        if discounted_allocation(i, v2, d, p) < a0 - 1e-12:
            bad += 1
    print('monotonicity violations in 3,000 random instances:', bad)
