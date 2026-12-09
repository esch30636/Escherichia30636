"""用交叉熵和小批量梯度下降训练逻辑斯蒂回归，标签为 +1 和 -1。"""

import numpy as np


def _stable_ce(z):
    """ln(1+exp(-z)) 的稳定计算。"""
    return np.log1p(np.exp(-np.abs(z))) + np.clip(-z, 0, None)


def logistic_gd(X, y, lr=0.1, epochs=300, batch_size=None, seed=0, w0=None):
    """（小批量）梯度下降训练逻辑斯蒂回归。返回 (w, 每epoch损失)。"""
    rng = np.random.default_rng(seed)
    Xa = np.hstack([np.ones((len(X), 1)), X])
    n, d = Xa.shape
    batch_size = n if batch_size is None else min(batch_size, n)
    w = np.zeros(d) if w0 is None else np.array(w0, dtype=float)
    hist = []
    for _ in range(epochs):
        perm = rng.permutation(n)
        epoch_loss = 0.0
        for start in range(0, n, batch_size):
            idx = perm[start:start + batch_size]
            X_batch, y_batch = Xa[idx], y[idx]
            margin = y_batch * (X_batch @ w)
            sigmoid_margin = 1.0 / (1.0 + np.exp(-margin))
            gradient = -(X_batch.T @ (y_batch * (1.0 - sigmoid_margin))) / len(idx)
            w = w - lr * gradient
            epoch_loss += _stable_ce(margin).sum()
        hist.append(epoch_loss / n)
    return w, hist


def loss_of(w, X, y):
    Xa = np.hstack([np.ones((len(X), 1)), X])
    return float(np.mean(_stable_ce(y * (Xa @ w))))


def prob_pos(w, X):
    Xa = np.hstack([np.ones((len(X), 1)), X])
    return 1.0 / (1.0 + np.exp(-(Xa @ w)))


def predict(w, X):
    return np.where(prob_pos(w, X) >= 0.5, 1.0, -1.0)


if __name__ == "__main__":
    rng = np.random.default_rng(0)
    X1 = rng.multivariate_normal([-1.5, -1.], np.eye(2), 80)
    X2 = rng.multivariate_normal([1.5, 1.], np.eye(2), 80)
    X = np.vstack([X1, X2])
    y = np.r_[np.ones(80), -np.ones(80)]
    w, hist = logistic_gd(X, y, lr=0.1, epochs=300)
    acc = float(np.mean(predict(w, X) == y))
    print("得到的 b、w1、w2", np.array2string(w, precision=4))
    print("交叉熵从", round(hist[0], 5), "降到", round(hist[-1], 5))
    print(f"训练样本分对了 {acc:.2%}")
    p = prob_pos(w, X[:5])
    print("前 5 个点分到 +1 类的概率", np.array2string(p, precision=4))
