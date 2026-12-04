"""Step 1: one bidder, no commitment. Skimming equilibrium with cutoffs 1 = theta_0 > theta_1 > ...

w_t = p^(t-1), w_{T+1} = 0, x_t = theta_t / theta_{t-1}.
Indifference of the cutoff type gives q_t = B_t theta_t with B_T = w_T, B_t = (w_t - w_{t+1}) + B_{t+1} x_{t+1}.
A_t = max_x { B_t x(1-x) + A_{t+1} x^2 },  x_t = B_t / (2 (B_t - A_{t+1})),  A_{T+1} = 0.
Revenue is A_1; commitment revenue is 1/4, so the share is 4 A_1.
"""
import math


def share(p, T):
    w = lambda t: p ** (t - 1) if t <= T else 0.0
    A_next, B, x_next = 0.0, w(T), None
    for t in range(T, 0, -1):
        if t < T:
            B = (w(t) - w(t + 1)) + B * x_next
        x = min(1.0, max(0.0, B / (2 * (B - A_next)))) if B > A_next else 1.0
        A_next, x_next = B * x * (1 - x) + A_next * x * x, x
    return 4 * A_next


def share_unlimited(p):
    s = math.sqrt(1 - p)
    return 2 * s / (1 + s)


def worst_case(T, grid=10000):
    best = min((share(k / grid, T), k / grid) for k in range(grid))
    return best


if __name__ == '__main__':
    print('T=2, p=0.5:', share(0.5, 2), ' formula (2-p)^2/(4-3p) =', (2 - 0.5) ** 2 / (4 - 1.5))
    print('long horizon vs closed form at p=0.9:', round(share(0.9, 2000), 6), round(share_unlimited(0.9), 6))
    for T in (2, 3, 5, 10):
        s, p = worst_case(T, 1000)
        print(f'T={T}: worst share {s:.3f} at p={p:.2f}')
