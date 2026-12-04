"""Full-information benchmark (progress report): the seller knows every valuation v_i and departure time d_i.

One item is sold per time step t = 1..D, and bidder i can be served at any t <= d_i, at most once.
  Version 1 (fixed values):    serving i at t is worth v_i            -> greedy by deadline, O(n log n)
  Version 2 (depreciation p):  serving i at t is worth v_i * p**(t-1) -> max-weight bipartite matching, O(n^3)
The subset dynamic program over (t, set of bidders served) is the earlier exact method, O(D * 2^n * n).
"""
import heapq
import numpy as np
from scipy.optimize import linear_sum_assignment


def greedy_fixed(v, d):
    """Version 1. Scan time backwards; at each step serve the most valuable bidder still eligible.
    Optimal because feasible sets of bidders form a scheduling matroid."""
    D = max(d)
    order = sorted(range(len(v)), key=lambda i: -d[i])
    heap, k, total, schedule = [], 0, 0.0, {}
    for t in range(D, 0, -1):
        while k < len(order) and d[order[k]] >= t:
            heapq.heappush(heap, (-v[order[k]], order[k])); k += 1
        if heap:
            val, i = heapq.heappop(heap); total -= val; schedule[t] = i
    return total, schedule


def matching_depreciating(v, d, p):
    """Version 2. Bidders on one side, time steps on the other, weight v_i p^(t-1) if t <= d_i."""
    n, D = len(v), max(d)
    W = np.zeros((n, D))
    for i in range(n):
        for t in range(1, min(d[i], D) + 1):
            W[i, t - 1] = v[i] * p ** (t - 1)
    rows, cols = linear_sum_assignment(W, maximize=True)
    schedule = {c + 1: r for r, c in zip(rows, cols) if W[r, c] > 0}
    return float(W[rows, cols].sum()), schedule


def subset_dp(v, d, p=1.0):
    """Earlier exact method: best value from step t on, given the set of bidders already served."""
    n, D = len(v), max(d)
    best = np.zeros(1 << n)                          # value-to-go at t = D + 1 is 0 for every set
    for t in range(D, 0, -1):
        new = best.copy()                            # option: sell nothing at t
        for mask in range(1 << n):
            b = new[mask]
            for i in range(n):
                if not mask >> i & 1 and d[i] >= t:
                    b = max(b, v[i] * p ** (t - 1) + best[mask | 1 << i])
            new[mask] = b
        best = new
    return float(best[0])


if __name__ == '__main__':
    import time
    rng = np.random.default_rng(0)
    for trial in range(200):                         # cross-check on small random instances
        n = int(rng.integers(1, 8)); v = rng.random(n).tolist(); d = rng.integers(1, 6, n).tolist()
        assert abs(greedy_fixed(v, d)[0] - subset_dp(v, d)) < 1e-9
        p = float(rng.uniform(0.3, 1))
        assert abs(matching_depreciating(v, d, p)[0] - subset_dp(v, d, p)) < 1e-9
    print('greedy and matching agree with the subset DP on 200 random instances')
    n = 16; v = rng.random(n).tolist(); d = rng.integers(1, n + 1, n).tolist()
    t0 = time.perf_counter(); a = matching_depreciating(v, d, 0.9)[0]; t1 = time.perf_counter()
    b = subset_dp(v, d, 0.9); t2 = time.perf_counter()
    print(f'16 bidders: matching {1000 * (t1 - t0):.2f} ms, subset DP {t2 - t1:.1f} s, same value: {abs(a - b) < 1e-9}')
