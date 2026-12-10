"""L2 编程1：PLA 算法和 Pocket 算法。"""

import numpy as np


def pla(X, y, max_iter=1000, seed=0):
    rng = np.random.default_rng(seed)
    X_aug = np.hstack([np.ones((len(X), 1)), X])
    w = np.zeros(3)
    for t in range(max_iter):
        wrong = np.flatnonzero(y * (X_aug @ w) <= 0)
        if wrong.size == 0:
            return w, t
        n = int(rng.choice(wrong))
        w = w + y[n] * X_aug[n]
    return w, max_iter


def pocket(X, y, max_iter=1000, seed=0):
    rng = np.random.default_rng(seed)
    X_aug = np.hstack([np.ones((len(X), 1)), X])
    w = np.zeros(3)

    def count_wrong(w_now):
        return int(np.sum(y * (X_aug @ w_now) <= 0))

    best_w = w.copy()
    best_wrong = count_wrong(best_w)
    for t in range(max_iter):
        wrong = np.flatnonzero(y * (X_aug @ w) <= 0)
        if wrong.size == 0:
            return w, t
        n = int(rng.choice(wrong))
        w = w + y[n] * X_aug[n]
        now_wrong = count_wrong(w)
        if now_wrong < best_wrong:
            best_w = w.copy()
            best_wrong = now_wrong
    return best_w, max_iter


if __name__ == "__main__":
    X1 = np.array([[3., 3.], [4., 3.], [1., 1.]])
    y1 = np.array([1., 1., -1.])
    w, times = pla(X1, y1)
    print("可分数据：PLA 修正 %d 次后收敛，w = %s" % (times, np.round(w, 3)))
    test = np.array([1., 0., 1.])
    print("测试样本 (0,1)：判为 %+d 类" % (1 if w @ test > 0 else -1))

    X2 = np.array([[0.2, 0.7], [0.3, 0.3], [0.4, 0.5], [0.6, 0.5], [0.1, 0.4],
                   [0.4, 0.6], [0.6, 0.2], [0.7, 0.4], [0.8, 0.6], [0.7, 0.5]])
    y2 = np.array([1, 1, 1, 1, 1, -1, -1, -1, -1, -1], dtype=float)
    X2_aug = np.hstack([np.ones((10, 1)), X2])
    w_pla, _ = pla(X2, y2, max_iter=200)
    w_pk, _ = pocket(X2, y2, max_iter=200)
    print("不可分数据：PLA 错 %d 个，Pocket 错 %d 个"
          % (int(np.sum(y2 * (X2_aug @ w_pla) <= 0)),
             int(np.sum(y2 * (X2_aug @ w_pk) <= 0))))
    print("Pocket 的 w =", np.round(w_pk, 3))
