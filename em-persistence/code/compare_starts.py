"""Run EM from 200 random starts and count which solution each run settles on."""
from collections import Counter
import numpy as np
from em_model import simulate, e_step, m_step

X = simulate()
for name, w in (('weights off', np.ones(len(X))), ('weights on', X[:, 1] - X[:, 0])):
    rng = np.random.default_rng(0)
    found, means, split = Counter(), {}, 0
    for _ in range(200):
        mu = X[rng.choice(len(X), 2, replace=False)]
        S = np.array([np.eye(2) * rng.uniform(.5, 6)] * 2)
        pi, old = np.array([.5, .5]), -np.inf
        for _ in range(400):
            r, ll = e_step(X, w, pi, mu, S)
            if abs(ll - old) < 1e-7:
                break
            old = ll
            pi, mu, S = m_step(X, w, r)
        own = r.argmax(1)  # the first 32 points are the two real groups of 16
        split += np.bincount(own[:16]).argmax() != np.bincount(own[16:32]).argmax()
        found[round(ll, 1)] += 1
        means[round(ll, 1)] = mu[np.argsort(mu[:, 0])].round(2).tolist()
    print(f'{name}: real groups kept apart in {split} of 200 runs')
    for ll in sorted(found, reverse=True):
        print(f'   log-likelihood {ll}: {found[ll]} runs, means {means[ll]}')
