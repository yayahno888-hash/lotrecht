import numpy as np
def lm(f, p, it=200, lam=1e-3):
    p = np.array(p, float)
    for _ in range(it):
        r = f(p); J = np.zeros((len(r), len(p)))
        for j in range(len(p)):
            dp = np.zeros_like(p); dp[j] = 1e-6 * max(1, abs(p[j])); J[:, j] = (f(p + dp) - r) / dp[j]
        A = J.T @ J; g = J.T @ r
        while True:
            step = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-9), -g)
            if (f(p + step) ** 2).sum() < (r ** 2).sum(): p += step; lam *= 0.3; break
            lam *= 10
            if lam > 1e12: return p
    return p
