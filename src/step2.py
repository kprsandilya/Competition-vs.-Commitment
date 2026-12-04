"""Step 2: n bidders, one item per step, no commitment (Proposition 5 of the paper).

State (m, tau): bidders and steps left, valuations uniform on [0, u]; everything scales with u, so u = 1.
The seller picks a cutoff c; the highest remaining bidder buys if its valuation is at least c.
R(m, tau) is equilibrium revenue, Q(m, tau) the expected discounted number of sales.

step2_reference.dpfast is the original solver (grid search over c). dp() below is the same recursion,
vectorized over m. The objective J(c) has one critical point,
J'(c) = c^(m-1) [ m (B - pQ2) - (m+1)(A - p(R2+Q2)) c ], so the optimal cutoff is that point clipped to [0, 1].
"""
import numpy as np
from commitment import commit_revenue


def dp(n, T, p, return_cutoffs=False):
    R = np.zeros(n + 1); Q = np.zeros(n + 1)
    m = np.arange(1, n + 1, dtype=float)
    cuts = []
    for _ in range(T):
        R1, Q1, R2, Q2 = R[:-1], Q[:-1], R[1:], Q[1:]
        A = (2 + p * (R1 + Q1)) * m / (m + 1); B = 1 + p * Q1
        num = m * (B - p * Q2); den = (m + 1) * (A - p * (R2 + Q2))
        with np.errstate(divide='ignore', invalid='ignore'):
            c = np.where(den > 0, np.clip(num / den, 0, 1), (num >= 0).astype(float))
        cm = c ** m; cm1 = cm * c
        Rn = A * (1 - cm1) - B * (1 - cm) + p * (R2 + Q2) * cm1 - p * Q2 * cm
        Qn = (1 - cm) * (1 + p * Q1) + cm * p * Q2
        R = np.concatenate(([0.0], Rn)); Q = np.concatenate(([0.0], Qn))
        if return_cutoffs:
            cuts.append(np.concatenate(([1.0], c)))
    return (R, cuts) if return_cutoffs else R


def share(n, T, p):
    return float(dp(n, T, p)[n] / commit_revenue(n, T, p))


def long_horizon(p, mult=20):
    """Horizon used for 'unlimited': 20/(1-p) steps. Checked to be long enough for p <= 0.9997;
    p = 0.9998 needs 30/(1-p) (see conjecture/README)."""
    return int(round(mult / (1 - p)))


if __name__ == '__main__':
    from step2_reference import dpfast
    R_ref = dpfast(10, 200, 0.9)[0][10, 200]
    print('reference solver', R_ref, ' vectorized', dp(10, 200, 0.9)[10])
    print('10 bidders, p=0.9: long horizon', round(share(10, 200, 0.9), 3), ' 5 items', round(share(10, 5, 0.9), 3))
