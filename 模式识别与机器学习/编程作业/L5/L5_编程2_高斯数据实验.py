"""L5 编程2：70/30 高斯数据上比较四种 SVM，画分类面、间隔面并标支撑向量。"""

import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from L5_编程1_三种SVM实现 import TOL, dual_svm, primal_svm

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
os.makedirs(OUT, exist_ok=True)

M1 = [-5., 0.]
M2 = [0., 5.]
TEST_FRAC = 0.3
C = 1.0


def make_data(m1, m2, n_per=200, test_frac=TEST_FRAC, seed=0, cov_scale=1.0):
    rng = np.random.default_rng(seed)
    cov = cov_scale * np.eye(2)
    X_pos = rng.multivariate_normal(m1, cov, n_per)
    X_neg = rng.multivariate_normal(m2, cov, n_per)
    X = np.vstack([X_pos, X_neg])
    y = np.r_[np.ones(n_per), -np.ones(n_per)]
    order = rng.permutation(len(y))
    n_test = int(round(len(y) * test_frac))
    return X[order[n_test:]], y[order[n_test:]], X[order[:n_test]], y[order[:n_test]]


def decision_fn(model, kind):
    if kind == "primal":
        w, b = model["w"], model["b"]
        return lambda Xt: Xt @ w + b
    return model["decision"]


def main(m1, m2, tag):
    X_train, y_train, X_test, y_test = make_data(m1, m2)
    print("数据：每类 200，训练 %d / 测试 %d，C=%s" % (len(y_train), len(y_test), C))
    models = [("Primal-SVM", primal_svm(X_train, y_train, C=C), "primal"),
              ("Dual-SVM", dual_svm(X_train, y_train, C=C, kernel="linear"), "linear"),
              ("Kernel-SVM(poly4)", dual_svm(X_train, y_train, C=C, kernel="poly", degree=4), "poly4"),
              ("Kernel-SVM(rbf)", dual_svm(X_train, y_train, C=C, kernel="rbf", gamma=0.1), "rbf")]

    fig, axes = plt.subplots(2, 2, figsize=(13, 12))
    xx, yy = np.meshgrid(np.linspace(X_train[:, 0].min() - 1, X_train[:, 0].max() + 1, 200),
                         np.linspace(X_train[:, 1].min() - 1, X_train[:, 1].max() + 1, 200))
    grid = np.c_[xx.ravel(), yy.ravel()]
    for ax, (name, model, kind) in zip(axes.ravel(), models):
        dec = decision_fn(model, kind)
        acc_tr = float(np.mean(np.sign(dec(X_train)) == y_train))
        acc_te = float(np.mean(np.sign(dec(X_test)) == y_test))
        print("%-18s 训练 %.2f%% | 测试 %.2f%%" % (name, acc_tr * 100, acc_te * 100))
        if kind != "primal":
            alpha, sv = model["alpha"], model["sv"]
            print("   支撑向量 %d 个: %s" % (len(sv), sv.tolist()))
            g_all = dec(X_train)
            on_margin = np.abs(np.abs(g_all) - 1) < 0.05
            print("   落在间隔面上的样本 %d 个，其中非支撑向量: %s"
                  % (int(on_margin.sum()),
                     np.where(on_margin & (alpha <= TOL))[0].tolist() or "无"))
            print("   alpha=C 的 %d 个, 0<alpha<C 的 %d 个"
                  % (int(np.sum(alpha >= C - 1e-6)),
                     int(np.sum((alpha > 1e-4) & (alpha < C - 1e-4)))))
        for label, marker in ((1, "o"), (-1, "^")):
            sel_tr = y_train == label
            ax.scatter(X_train[sel_tr, 0], X_train[sel_tr, 1], marker=marker, s=30,
                       edgecolors="k", linewidths=.3, label="训练 %+d 类" % label)
            sel_te = y_test == label
            ax.scatter(X_test[sel_te, 0], X_test[sel_te, 1], marker=marker, s=30,
                       alpha=.4, edgecolors="k", linewidths=.3, label="测试 %+d 类" % label)
        g = dec(grid).reshape(xx.shape)
        ax.contour(xx, yy, g, levels=[0], colors="r", linewidths=2)
        ax.contour(xx, yy, g, levels=[-1, 1], colors="b", linestyles="--", linewidths=1)
        if kind != "primal":
            sv = model["sv"]
            ax.scatter(X_train[sv, 0], X_train[sv, 1], s=160, facecolors="none",
                       edgecolors="m", linewidths=1.6, label="支撑向量")
        ax.set_title("%s | 训练 %.1f%% 测试 %.1f%%" % (name, acc_tr * 100, acc_te * 100))
        ax.legend(fontsize=7, loc="upper right")
        ax.grid(alpha=.3)
    fig.suptitle("L5 %s：分类面(红)、间隔面 g=±1(蓝虚线)、支撑向量(品红圈)" % tag)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "L5_%s_SVM对比.png" % tag), dpi=150)
    plt.close(fig)
    print("图已保存: results/L5_%s_SVM对比.png" % tag)


if __name__ == "__main__":
    main(M1, M2, "编程2")
