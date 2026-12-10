"""L4-1 编程2：高斯数据上求 Fisher 投影方向和阈值，统计正确率并作图。"""

import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
os.makedirs(OUT, exist_ok=True)

M1 = [-5., 0.]
M2 = [0., 5.]


def make_data(m1, m2, n_per=200, test_frac=0.2, seed=0, cov_scale=1.0):
    rng = np.random.default_rng(seed)
    cov = cov_scale * np.eye(2)
    X_pos = rng.multivariate_normal(m1, cov, n_per)
    X_neg = rng.multivariate_normal(m2, cov, n_per)
    X = np.vstack([X_pos, X_neg])
    y = np.r_[np.ones(n_per), -np.ones(n_per)]
    order = rng.permutation(len(y))
    n_test = int(round(len(y) * test_frac))
    return X[order[n_test:]], y[order[n_test:]], X[order[:n_test]], y[order[:n_test]]


def fisher_lda(X, y):
    X1, X2 = X[y == 1], X[y == -1]
    n1, n2 = len(X1), len(X2)
    m1, m2 = X1.mean(0), X2.mean(0)
    Sw = (X1 - m1).T @ (X1 - m1) + (X2 - m2).T @ (X2 - m2)
    w = np.linalg.solve(Sw, m1 - m2)
    w = w / np.linalg.norm(w)
    m1p, m2p = m1 @ w, m2 @ w
    y0 = (n1 * m1p + n2 * m2p) / (n1 + n2)
    return w, y0, (m1p, m2p)


def predict(w, y0, X):
    return np.where(X @ w > y0, 1.0, -1.0)


if __name__ == "__main__":
    X_train, y_train, X_test, y_test = make_data(M1, M2)
    w, y0, (m1p, m2p) = fisher_lda(X_train, y_train)
    acc_tr = float(np.mean(predict(w, y0, X_train) == y_train))
    acc_te = float(np.mean(predict(w, y0, X_test) == y_test))
    print("数据：每类 200，训练 %d / 测试 %d" % (len(y_train), len(y_test)))
    print("投影方向 w =", np.round(w, 4), "| 阈值 y0 = %.4f" % y0)
    print("训练 %.2f%% | 测试 %.2f%%" % (acc_tr * 100, acc_te * 100))

    fig, axes = plt.subplots(1, 2, figsize=(13, 5.6), gridspec_kw={"width_ratios": [1.4, 1]})
    ax = axes[0]
    for name, Xs, ys, alpha in (("训练", X_train, y_train, 1.0),
                                ("测试", X_test, y_test, 0.45)):
        for label, marker in ((1, "o"), (-1, "^")):
            sel = ys == label
            ax.scatter(Xs[sel, 0], Xs[sel, 1], marker=marker, s=35, alpha=alpha,
                       edgecolors="k", linewidths=.3, label="%s集 %+d 类" % (name, label))
    cen = X_train.mean(0)
    ax.annotate("", xy=cen + 3 * w, xytext=cen,
                arrowprops=dict(arrowstyle="-|>", color="r", lw=2))
    ax.text(*(cen + 3 * w), " w", color="r", fontsize=12)
    perp = np.array([-w[1], w[0]])
    x0 = cen + (y0 - cen @ w) * w
    t = np.linspace(-8, 8, 2)
    ax.plot(x0[0] + t * perp[0], x0[1] + t * perp[1], "g--", lw=2, label="分类阈值 w·x=y0")
    ax.set_xlabel("x1"); ax.set_ylabel("x2")
    ax.set_title("L4-1 编程2：数据、投影方向与分类阈值")
    ax.legend(fontsize=8); ax.grid(alpha=.3)

    ax = axes[1]
    proj = X_train @ w
    bins = np.linspace(proj.min() - .5, proj.max() + .5, 40)
    for label, color in ((1, "tab:blue"), (-1, "tab:orange")):
        ax.hist(proj[y_train == label], bins=bins, alpha=.55, color=color,
                label="训练 %+d 类" % label)
    ax.axvline(y0, color="g", ls="--", lw=2, label="阈值 y0=%.2f" % y0)
    ax.axvline(m1p, color="tab:blue", ls=":", lw=1)
    ax.axvline(m2p, color="tab:orange", ls=":", lw=1)
    ax.set_xlabel("投影 y = w·x"); ax.set_ylabel("频数")
    ax.set_title("训练样本的一维投影"); ax.legend(fontsize=8); ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "L4-1_编程2_Fisher实验.png"), dpi=150)
    plt.close(fig)
    print("图已保存: results/L4-1_编程2_Fisher实验.png")
