"""L3 编程1：广义逆和梯度下降两种方法求最小误差平方和解。"""

import numpy as np


def lstsq_pinv(X, y):
    X_aug = np.hstack([np.ones((len(X), 1)), X])
    return np.linalg.pinv(X_aug) @ y


def loss_of(w, X, y):
    X_aug = np.hstack([np.ones((len(X), 1)), X])
    return float(np.mean((X_aug @ w - y) ** 2))


def lstsq_gd(X, y, lr=0.05, epochs=200, batch_size=None, seed=0):
    rng = np.random.default_rng(seed)
    X_aug = np.hstack([np.ones((len(X), 1)), X])
    n = len(y)
    batch = n if batch_size is None else min(batch_size, n)
    w = np.zeros(3)
    history = []
    for _ in range(epochs):
        order = rng.permutation(n)
        for start in range(0, n, batch):
            idx = order[start:start + batch]
            error = X_aug[idx] @ w - y[idx]
            grad = (2.0 / len(idx)) * (X_aug[idx].T @ error)
            w = w - lr * grad
        history.append(loss_of(w, X, y))
    return w, history


if __name__ == "__main__":
    X = np.array([[0.2, 0.7], [0.3, 0.3], [0.4, 0.5], [0.6, 0.5], [0.1, 0.4],
                  [0.4, 0.6], [0.6, 0.2], [0.7, 0.4], [0.8, 0.6], [0.7, 0.5]])
    y = np.array([1, 1, 1, 1, 1, -1, -1, -1, -1, -1], dtype=float)

    w_pinv = lstsq_pinv(X, y)
    w_gd, history = lstsq_gd(X, y, lr=0.5, epochs=300)
    print("广义逆 w =", np.round(w_pinv, 6), "损失", round(loss_of(w_pinv, X, y), 6))
    print("梯度下降 w =", np.round(w_gd, 6), "损失", round(loss_of(w_gd, X, y), 6))
    print("两解差距 =", round(float(np.linalg.norm(w_gd - w_pinv)), 6))
    print("第 1 轮损失", round(history[0], 4), "最后一轮", round(history[-1], 4))
