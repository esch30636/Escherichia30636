"""用广义逆和梯度下降求最小二乘解，权向量首项是截距。"""

import numpy as np


def lstsq_pinv(X, y):
    """广义逆（伪逆）闭式解。"""
    Xa = np.hstack([np.ones((len(X), 1)), X])
    return np.linalg.pinv(Xa) @ y


def loss(w, Xa, y):
    return float(np.mean((Xa @ w - y) ** 2))


def lstsq_gd(X, y, lr=0.05, epochs=200, batch_size=None, seed=0, w0=None):
    """（小批量）梯度下降。返回 (w, 每个epoch的平均损失列表)。"""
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
            residual = X_batch @ w - y_batch
            gradient = (2.0 / len(idx)) * (X_batch.T @ residual)
            w = w - lr * gradient
            epoch_loss += loss(w, X_batch, y_batch) * len(idx)
        hist.append(epoch_loss / n)
    return w, hist


if __name__ == "__main__":
    X = np.array([[0.2, 0.7], [0.3, 0.3], [0.4, 0.5], [0.6, 0.5], [0.1, 0.4],
                  [0.4, 0.6], [0.6, 0.2], [0.7, 0.4], [0.8, 0.6], [0.7, 0.5]])
    y = np.array([1, 1, 1, 1, 1, -1, -1, -1, -1, -1], dtype=float)
    Xa = np.hstack([np.ones((10, 1)), X])

    w_p = lstsq_pinv(X, y)
    w_g, hist = lstsq_gd(X, y, lr=0.5, epochs=300)
    print("广义逆的 w =", np.round(w_p, 6), "损失", round(loss(w_p, Xa, y), 8))
    print("全批量梯度下降跑 300 轮，lr=0.5")
    print("得到 w =", np.round(w_g, 6), "损失", round(loss(w_g, Xa, y), 8))
    print(f"两个 w 的距离是 {np.linalg.norm(w_g - w_p):.2e}")
    print("第一轮损失", round(hist[0], 6), "最后一轮", round(hist[-1], 6))
