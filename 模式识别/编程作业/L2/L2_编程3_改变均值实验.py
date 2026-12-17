"""L2 编程3：均值改成 [1,0] 和 [0,1]（两类重叠），其余同第 2 题。"""

import os
import time

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
os.makedirs(OUT, exist_ok=True)

M1 = [1., 0.]
M2 = [0., 1.]
N_PER = 200
MAX_ITER = 2000


def make_data(m1, m2, n_per=N_PER, test_frac=0.2, seed=0, cov_scale=1.0):
    rng = np.random.default_rng(seed)
    cov = cov_scale * np.eye(2)
    X_pos = rng.multivariate_normal(m1, cov, n_per)
    X_neg = rng.multivariate_normal(m2, cov, n_per)
    X = np.vstack([X_pos, X_neg])
    y = np.r_[np.ones(n_per), -np.ones(n_per)]
    order = rng.permutation(len(y))
    n_test = int(round(len(y) * test_frac))
    return X[order[n_test:]], y[order[n_test:]], X[order[:n_test]], y[order[:n_test]]


def run_pla_or_pocket(X, y, max_iter=MAX_ITER, seed=0, use_pocket=False):
    rng = np.random.default_rng(seed)
    X_aug = np.hstack([np.ones((len(X), 1)), X])
    w = np.zeros(3)

    def count_wrong(w_now):
        return int(np.sum(y * (X_aug @ w_now) <= 0))

    best_w, best_wrong = w.copy(), count_wrong(w)
    for t in range(max_iter):
        wrong = np.flatnonzero(y * (X_aug @ w) <= 0)
        if wrong.size == 0:
            return w, True
        n = int(rng.choice(wrong))
        w = w + y[n] * X_aug[n]
        if use_pocket:
            now_wrong = count_wrong(w)
            if now_wrong < best_wrong:
                best_w, best_wrong = w.copy(), now_wrong
    return (best_w if use_pocket else w), False


def accuracy(w, X, y):
    X_aug = np.hstack([np.ones((len(X), 1)), X])
    return float(np.mean(np.sign(X_aug @ w) == y))


def draw(w, X_train, y_train, X_test, y_test, title, path):
    fig, ax = plt.subplots(figsize=(7, 6))
    for name, Xs, ys, alpha in (("训练", X_train, y_train, 1.0),
                                ("测试", X_test, y_test, 0.45)):
        for label, marker in ((1, "o"), (-1, "^")):
            sel = ys == label
            ax.scatter(Xs[sel, 0], Xs[sel, 1], marker=marker, s=35, alpha=alpha,
                       edgecolors="k", linewidths=.3, label="%s集 %+d 类" % (name, label))
    xs = np.linspace(X_train[:, 0].min() - 1, X_train[:, 0].max() + 1, 100)
    if abs(w[2]) > 1e-12:
        ax.plot(xs, -(w[0] + w[1] * xs) / w[2], "r-", lw=2, label="分类面")
    ax.set_xlabel("x1"); ax.set_ylabel("x2"); ax.set_title(title)
    ax.legend(fontsize=8); ax.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)


if __name__ == "__main__":
    X_train, y_train, X_test, y_test = make_data(M1, M2)
    print("均值改成", M1, M2)
    print("每类", N_PER, "个，训练", len(y_train), "测试", len(y_test))
    for name, use_pocket in (("PLA", False), ("Pocket", True)):
        start = time.perf_counter()
        w, converged = run_pla_or_pocket(X_train, y_train, use_pocket=use_pocket)
        cost = time.perf_counter() - start
        print(name, "收敛", converged, "迭代上限", MAX_ITER, "用时", round(cost, 4), "秒")
        print(f"训练 {accuracy(w, X_train, y_train):.2%}，测试 {accuracy(w, X_test, y_test):.2%}")
        draw(w, X_train, y_train, X_test, y_test, "L2 编程3：%s 分类面" % name,
             os.path.join(OUT, "L2_编程3_%s_分类面.png" % name))
    print("分类面图在 results")
