"""L4-2 编程1：逻辑斯蒂回归，交叉熵损失 + 梯度下降，标签 +1/-1。"""

import numpy as np


def stable_ce(z):
    return np.log1p(np.exp(-np.abs(z))) + np.clip(-z, 0, None)


def logistic_gd(X, y, lr=0.1, epochs=300, batch_size=None, seed=0):
    rng = np.random.default_rng(seed)
    X_aug = np.hstack([np.ones((len(X), 1)), X])
    n = len(y)
    batch = n if batch_size is None else min(batch_size, n)
    w = np.zeros(3)
    history = []
    for _ in range(epochs):
        order = rng.permutation(n)
        total = 0.0
        for start in range(0, n, batch):
            idx = order[start:start + batch]
            z = y[idx] * (X_aug[idx] @ w)
            grad = -(X_aug[idx].T @ (y[idx] * (1.0 - 1.0 / (1.0 + np.exp(-z))))) / len(idx)
            w = w - lr * grad
            total += stable_ce(z).sum()
        history.append(total / n)
    return w, history


def loss_of(w, X, y):
    X_aug = np.hstack([np.ones((len(X), 1)), X])
    return float(np.mean(stable_ce(y * (X_aug @ w))))


def prob_pos(w, X):
    X_aug = np.hstack([np.ones((len(X), 1)), X])
    return 1.0 / (1.0 + np.exp(-(X_aug @ w)))


def predict(w, X):
    return np.where(prob_pos(w, X) >= 0.5, 1.0, -1.0)


if __name__ == "__main__":
    rng = np.random.default_rng(0)
    X1 = rng.multivariate_normal([-1.5, -1.], np.eye(2), 80)
    X2 = rng.multivariate_normal([1.5, 1.], np.eye(2), 80)
    X = np.vstack([X1, X2])
    y = np.r_[np.ones(80), -np.ones(80)]
    w, history = logistic_gd(X, y, lr=0.1, epochs=300)
    print("w =", np.round(w, 4))
    print("损失 %.5f -> %.5f" % (history[0], history[-1]))
    print("训练正确率 %.2f%%" % (100 * np.mean(predict(w, X) == y)))
    print("前 5 个样本 P(y=+1|x):", np.round(prob_pos(w, X[:5]), 4))
