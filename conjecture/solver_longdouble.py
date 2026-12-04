DT = __import__("numpy").longdouble
import json, sys, time, numpy as np
from scipy.stats import binom

def commit_at(ns, p):
    """C(n) over a long horizon, for selected n."""
    nmax = max(ns); G = np.zeros(nmax + 1)
    for K in range(1, nmax + 1):
        G[K] = p * G[K - 1] + K
    S = G / (np.arange(nmax + 1) + 1)
    return {n: float(binom.pmf(np.arange(n + 1), n, 0.5) @ S[:n + 1]) for n in ns}

def dp_vec(n, T, p):
    R = np.zeros(n + 1, dtype=DT); Q = np.zeros(n + 1, dtype=DT); p = DT(p)
    m = np.arange(1, n + 1, dtype=DT); mf = m / (m + 1)
    Rn = np.empty(n, dtype=DT); Qn = np.empty(n, dtype=DT)
    for tau in range(T):
        R1, Q1, R2, Q2 = R[:-1], Q[:-1], R[1:], Q[1:]
        A = (2 + p * (R1 + Q1)) * mf; Bc = 1 + p * Q1
        num = m * (Bc - p * Q2); den = (m + 1) * (A - p * (R2 + Q2))
        with np.errstate(divide='ignore', invalid='ignore'):
            cs = np.where(den > 0, np.clip(num / den, 0, 1), (num >= 0).astype(DT))
        cm = cs ** m; cm1 = cm * cs
        Rn[:] = A * (1 - cm1) - Bc * (1 - cm) + p * (R2 + Q2) * cm1 - p * Q2 * cm
        Qn[:] = (1 - cm) * (1 + p * Q1) + cm * p * Q2
        R[1:] = Rn; Q[1:] = Qn
    return R

