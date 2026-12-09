"""PLA 和 Pocket 都从错分点中随机选一个更新。Pocket 额外记住错分最少的权向量。"""

import numpy as np


def pla(X, y, max_iter=1000, w0=None, seed=0, verbose=False):
    """感知器学习算法。返回 (w, 迭代次数, 是否收敛)。"""
    rng = np.random.default_rng(seed)
    Xa = np.hstack([np.ones((len(X), 1)), X])
    w = np.zeros(Xa.shape[1]) if w0 is None else np.array(w0, dtype=float)
    for t in range(1, max_iter + 1):
        mistakes = np.flatnonzero(y * (Xa @ w) <= 0)
        if mistakes.size == 0:
            return w, t - 1, True
        n = int(rng.choice(mistakes))
        w = w + y[n] * Xa[n]
        if verbose:
            print("第", t, "步用了样本", n, "w =", np.round(w, 3))
    return w, max_iter, y * (Xa @ w) > 0


def pocket(X, y, max_iter=1000, w0=None, seed=0, verbose=False):
    """Pocket 算法。返回 (w_pocket, 迭代次数, 口袋错分数)。"""
    rng = np.random.default_rng(seed)
    Xa = np.hstack([np.ones((len(X), 1)), X])
    w = np.zeros(Xa.shape[1]) if w0 is None else np.array(w0, dtype=float)

    def count_errors(weights):
        return np.count_nonzero(y * (Xa @ weights) <= 0)

    best_w, best_errors = w.copy(), count_errors(w)
    for t in range(1, max_iter + 1):
        mistakes = np.flatnonzero(y * (Xa @ w) <= 0)
        if mistakes.size == 0:
            return best_w, t - 1, best_errors
        n = int(rng.choice(mistakes))
        w = w + y[n] * Xa[n]
        errors = count_errors(w)
        if errors < best_errors:
            best_w, best_errors = w, errors
        if verbose:
            print("第", t, "步用了样本", n, "这次错分", errors, "最少错分", best_errors)
    return best_w, max_iter, best_errors


if __name__ == "__main__":
    # 演示 1：线性可分小样本（L2 习题 1 的数据）
    X1 = np.array([[3., 3.], [4., 3.], [1., 1.]])
    y1 = np.array([1., 1., -1.])
    w, it, ok = pla(X1, y1, seed=0)
    print("可分的例子，PLA 跑了", it, "步，收敛", ok)
    print("w =", np.round(w, 3))
    label = int(np.sign(w @ [1, 0, 1]))
    print("点 (0, 1) 分到这一类", label)

    # 演示 2：线性不可分 10 样本（L2 习题 5 的数据）
    X2 = np.array([[0.2, 0.7], [0.3, 0.3], [0.4, 0.5], [0.6, 0.5], [0.1, 0.4],
                   [0.4, 0.6], [0.6, 0.2], [0.7, 0.4], [0.8, 0.6], [0.7, 0.5]])
    y2 = np.array([1, 1, 1, 1, 1, -1, -1, -1, -1, -1], dtype=float)
    w_pla, _, _ = pla(X2, y2, max_iter=200, seed=0)
    w_pk, it_pk, e_pk = pocket(X2, y2, max_iter=200, seed=0)
    Xa2 = np.hstack([np.ones((10, 1)), X2])
    e_pla = int(np.sum(y2 * (Xa2 @ w_pla) <= 0))
    print(f"不可分的例子，PLA 跑了 200 步，还错 {e_pla}/10，w =", np.round(w_pla, 3))
    print(f"Pocket 跑了 {it_pk} 步，最好的一次错 {e_pk}/10，w =", np.round(w_pk, 3))
