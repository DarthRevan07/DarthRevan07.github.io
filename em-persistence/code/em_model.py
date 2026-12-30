"""Weighted EM for a two-Gaussian mixture on a simulated persistence diagram."""
import numpy as np

def simulate():
    """66 (birth, death) points: two real groups of 16, plus 34 near-diagonal noise points."""
    s = 7
    def rnd():
        nonlocal s
        s = (s * 16807) % 2147483647
        return s / 2147483647
    def gauss():
        return np.sqrt(-2 * np.log(rnd())) * np.cos(6.283185 * rnd())
    pts = []
    for n, b, d, sb, sd in [(16, 1.6, 5.2, .35, .4), (16, 3.4, 8.2, .4, .45)]:
        for _ in range(n):
            x = b + sb * gauss(); y = d + sd * gauss()
            pts.append((x, y))
    for _ in range(34):
        b = .4 + 7.6 * rnd()
        pts.append((b, b + .12 + .45 * rnd()))
    return np.array(pts)

def e_step(X, w, pi, mu, S):
    """Responsibilities r[i, k] and the log-likelihood, with covariance S_k / w_i."""
    q = np.empty((len(X), len(pi)))
    for k in range(len(pi)):
        dx = X - mu[k]
        m = np.einsum('ni,ij,nj->n', dx, np.linalg.inv(S[k]), dx)
        q[:, k] = pi[k] * w / (2 * np.pi * np.sqrt(np.linalg.det(S[k]))) * np.exp(-.5 * w * m)
    z = q.sum(1)
    return q / z[:, None], np.log(z).sum()

def m_step(X, w, r):
    h = w[:, None] * r
    mu = (h.T @ X) / h.sum(0)[:, None]
    S = []
    for k in range(r.shape[1]):
        dx = X - mu[k]
        S.append((h[:, k, None] * dx).T @ dx / r[:, k].sum() + 1e-3 * np.eye(2))
    return r.mean(0), mu, np.array(S)

# Both runs start here. A and B are the two Gaussians.
START_MU = np.array([[.8, 7.], [5.5, 9.3]])
START_VAR = 4.0
TRUE_MU = np.array([[1.6, 5.2], [3.4, 8.2]])

def run(weighted, steps):
    X = simulate()
    w = X[:, 1] - X[:, 0] if weighted else np.ones(len(X))
    pi, mu, S = np.array([.5, .5]), START_MU, np.array([np.eye(2) * START_VAR] * 2)
    hist = []
    for _ in range(steps + 1):
        r, ll = e_step(X, w, pi, mu, S)
        hist.append(dict(pi=pi, mu=mu, S=S, r=r, ll=ll))
        pi, mu, S = m_step(X, w, r)
    return X, w, hist
