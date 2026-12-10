"""L4-1 编程1：Fisher 线性判别算法。"""

import numpy as np


def fisher_lda(X, y):
    X1, X2 = X[y == 1], X[y == -1]
    n1, n2 = len(X1), len(X2)
    m1, m2 = X1.mean(0), X2.mean(0)
    S1 = (X1 - m1).T @ (X1 - m1)
    S2 = (X2 - m2).T @ (X2 - m2)
    Sw = S1 + S2
    w = np.linalg.solve(Sw, m1 - m2)
    w = w / np.linalg.norm(w)
    m1p, m2p = m1 @ w, m2 @ w
    y0 = (n1 * m1p + n2 * m2p) / (n1 + n2)
    return w, y0, (m1p, m2p)


def predict(w, y0, X):
    return np.where(X @ w > y0, 1.0, -1.0)


if __name__ == "__main__":
    rng = np.random.default_rng(0)
    X1 = rng.multivariate_normal([-2., -1.], [[1, .5], [.5, 1]], 60)
    X2 = rng.multivariate_normal([2., 1.], [[1, -.5], [-.5, 1]], 60)
    X = np.vstack([X1, X2])
    y = np.r_[np.ones(60), -np.ones(60)]
    w, y0, (m1p, m2p) = fisher_lda(X, y)
    print("投影方向 w =", np.round(w, 4))
    print("阈值 y0 = %.4f（两类投影均值 %.4f / %.4f）" % (y0, m1p, m2p))
    print("训练正确率 %.2f%%" % (100 * np.mean(predict(w, y0, X) == y)))
