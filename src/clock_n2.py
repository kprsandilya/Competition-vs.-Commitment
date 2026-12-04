"""Explicit equilibrium for n = 2 bidders and T = 2 steps, no commitment (Section 7, "Implementation").

Step 1. The seller runs a clock whose position s falls from 1. A bidder of type v stops it at s = v (if v >= c)
and pays the scheduled price b(s). Losing bidders reveal only that they are below the winner.
Step 2.
  - after a sale at s = w: one bidder left, uniform on [0, w]; the seller posts the one-shot price p w / 2;
  - after no sale: both bidders uniform on [0, c]; the seller runs the optimal one-shot auction (reserve c / 2),
    which earns p c * 5/12 (second-price with reserve; revenue equivalence gives the same for first price).

Payoff of type v who stops the clock at s >= c (other bidder uses the equilibrium strategy):
  pi(v, s) = s (v - b(s)) + int_s^1 p (v - w/2)^+ dw.
Waiting (never stopping):
  pi_wait(v) = int_c^1 p (v - w/2)^+ dw + p * int_0^min(v,c) (v - max(c/2, w))^+ dw.
First-order condition at s = v:  (v b(v))' = (1 - p/2) v;  indifference of type c:  b(c) = c (1 - 3p/8).
So  b(v) = (1 - p/2) v / 2 + c^2 (1/2 - p/8) / v,  which falls on [c, v*] with v* = c sqrt((4 - p)/(4 - 2p)).
"""
import warnings
import numpy as np
from scipy.integrate import quad
from scipy.optimize import minimize_scalar
from step2 import dp
from step2_reference import dpfast

warnings.filterwarnings("ignore", message="The integral is probably divergent")  # kink at w = 2v; result is exact


def bid(v, c, p):
    return (1 - p / 2) * v / 2 + c * c * (0.5 - p / 8) / v


def pi_stop(v, s, c, p):
    lose = quad(lambda w: max(v - w / 2, 0.0), s, 1)[0]
    return s * (v - bid(s, c, p)) + p * lose


def pi_wait(v, c, p):
    later = quad(lambda w: max(v - w / 2, 0.0), c, 1)[0]
    now2 = quad(lambda w: max(v - max(c / 2, w), 0.0), 0, min(v, c))[0] if v > c / 2 else 0.0
    return p * (later + now2)


def revenue(c, p):
    """Seller's expected revenue with cutoff c: step-1 payments + step-2 revenue."""
    K = c * c * (0.5 - p / 8)
    step1 = (1 - p / 2) * (1 - c ** 3) / 3 + 2 * K * (1 - c)          # E[b(V_max); V_max >= c], V_max density 2v
    after_sale = p / 6 * (1 - c ** 3)                                 # E[p V_max / 4; V_max >= c]
    no_sale = c * c * p * c * 5 / 12
    return step1 + after_sale + no_sale


def check(p, grid=400):
    R, C, _ = dpfast(2, 2, p)[0], dpfast(2, 2, p)[2], None
    c_dp, R_dp = C[2, 2], R[2, 2]
    res = minimize_scalar(lambda c: -revenue(c, p), bounds=(0, 1), method='bounded', options={'xatol': 1e-10})
    c_star, R_star = res.x, -res.fun
    S = np.linspace(c_star, 1, grid)
    worst = 0.0                                                       # largest gain from any deviation
    for v in np.linspace(0.001, 1, grid):
        eq = pi_stop(v, v, c_star, p) if v >= c_star else pi_wait(v, c_star, p)
        best = max(max(pi_stop(v, s, c_star, p) for s in S), pi_wait(v, c_star, p))
        worst = max(worst, best - eq)
    vstar = c_star * np.sqrt((4 - p) / (4 - 2 * p))
    return dict(p=p, c_dp=c_dp, c_star=c_star, R_dp=R_dp, R_clock=R_star, R_at_dp_cut=revenue(c_dp, p),
                rel_diff=abs(R_star - R_dp) / R_dp, max_gain=worst, b_c=bid(c_star, c_star, p),
                b_min=bid(vstar, c_star, p), v_star=vstar)


if __name__ == '__main__':
    print(' p     cutoff(DP) cutoff(clock)  revenue(DP) revenue(clock)  diff     max deviation gain   b(c)    min b   at v*')
    for p in (0.5, 0.8, 0.9, 0.95):
        r = check(p)
        print(f"{p:<5} {r['c_dp']:.4f}     {r['c_star']:.4f}        {r['R_dp']:.5f}     {r['R_clock']:.5f}      "
              f"{100 * r['rel_diff']:.3f}%   {r['max_gain']:.2e}           {r['b_c']:.4f}  {r['b_min']:.4f}  {r['v_star']:.4f}")
