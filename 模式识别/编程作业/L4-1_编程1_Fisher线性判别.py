"""Fisher 二分类。投影后按两类样本数加权计算分类阈值。"""

import numpy as np


def fisher_lda(X, y):
    """两类 Fisher 线性判别。y ∈ {+1,-1}。返回 (w 单位化, 阈值 y0, 两类投影均值)。"""
    X1, X2 = X[y == 1], X[y == -1]
    n1, n2 = len(X1), len(X2)
    m1, m2 = X1.mean(0), X2.mean(0)
    centered1 = X1 - m1
    centered2 = X2 - m2
    within_scatter = centered1.T @ centered1 + centered2.T @ centered2
    w = np.linalg.solve(within_scatter, m1 - m2)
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
    acc = float(np.mean(predict(w, y0, X) == y))
    print("投影方向", np.round(w, 4))
    print("投影后的两个均值", round(m1p, 4), round(m2p, 4))
    print("阈值取", round(y0, 4))
    print(f"训练集上分对了 {acc:.2%}")
