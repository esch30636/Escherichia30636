"""对两组高斯样本训练 PLA 和 Pocket，比较迭代次数、用时和分类面。"""

import os
import time

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from gaussian_data import make_data as split_gaussian_data

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
os.makedirs(OUT, exist_ok=True)

M1, M2 = [-5., 0.], [0., 5.]
N_PER, TEST_FRAC, SEED = 200, 0.2, 0
MAX_ITER = 1000


def make_data(m1, m2, n_per=N_PER, test_frac=TEST_FRAC, seed=SEED, cov_scale=1.0):
    return split_gaussian_data(m1, m2, n_per, test_frac, seed, cov_scale)


def run(X, y, max_iter=MAX_ITER, seed=0, use_pocket=True, strategy="random"):
    rng = np.random.default_rng(seed)
    Xa = np.hstack([np.ones((len(X), 1)), X])
    w = np.zeros(Xa.shape[1])
    best_w = w.copy()
    best_errors = np.count_nonzero(y * (Xa @ w) <= 0)
    for step in range(max_iter):
        mistakes = np.flatnonzero(y * (Xa @ w) <= 0)
        if not mistakes.size:
            return w, step, True
        n = rng.choice(mistakes) if strategy == "random" else mistakes[0]
        w = w + y[n] * Xa[n]
        if use_pocket:
            errors = np.count_nonzero(y * (Xa @ w) <= 0)
            if errors < best_errors:
                best_w, best_errors = w, errors
    return (best_w if use_pocket else w), max_iter, False


def pla(X, y, max_iter=MAX_ITER, seed=0):
    w, steps, _ = run(X, y, max_iter, seed, use_pocket=False)
    return w, steps


def pocket(X, y, max_iter=MAX_ITER, seed=0):
    w, steps, _ = run(X, y, max_iter, seed, use_pocket=True)
    return w, steps


def acc(w, X, y):
    Xa = np.hstack([np.ones((len(X), 1)), X])
    return float(np.mean(np.sign(Xa @ w) == y))


def draw(w, Xtr, ytr, Xte, yte, title, path):
    fig, ax = plt.subplots(figsize=(7, 6))
    for split, Xs, ys, alpha in (("训练", Xtr, ytr, 1.0), ("测试", Xte, yte, 0.45)):
        for c, mk in ((1, "o"), (-1, "^")):
            m = ys == c
            ax.scatter(Xs[m, 0], Xs[m, 1], marker=mk, s=35, alpha=alpha,
                       edgecolors="k", linewidths=.3,
                       label="%s集 类%+d" % (split, c))
    xs = np.linspace(Xtr[:, 0].min() - 1, Xtr[:, 0].max() + 1, 100)
    if abs(w[2]) > 1e-12:
        ax.plot(xs, -(w[0] + w[1] * xs) / w[2], "r-", lw=2, label="分类面")
    ax.set_xlabel("x1")
    ax.set_ylabel("x2")
    ax.set_title(title)
    ax.legend(loc="best", fontsize=8)
    ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    Xtr, ytr, Xte, yte = make_data(M1, M2)
    print("两类均值", M1, M2, "协方差 I，每类", N_PER, "个")
    print("训练", len(ytr), "个，测试", len(yte), "个")
    for name, train in (("PLA", pla), ("Pocket", pocket)):
        start = time.perf_counter()
        w, steps = train(Xtr, ytr)
        elapsed = time.perf_counter() - start
        train_acc = acc(w, Xtr, ytr)
        test_acc = acc(w, Xte, yte)
        print(name, "跑了", steps, "步，用了", round(elapsed, 4), "秒")
        print(f"训练对了 {train_acc:.2%}，测试对了 {test_acc:.2%}，w =", np.round(w, 4))
        draw(w, Xtr, ytr, Xte, yte,
             "L2 编程2：%s 分类面（m1=[-5,0], m2=[0,5]）" % name,
             os.path.join(OUT, "L2_编程2_%s_分类面.png" % name))
    print("两张分类面图在 results 下面，文件名以 L2_编程2 开头")
