"""用同一批高斯样本比较四种 SVM 的分类面、间隔面和支撑向量。"""

import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from L5_编程1_三种SVM实现 import TOL, dual_svm, primal_svm
from gaussian_data import make_data as split_gaussian_data

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
os.makedirs(OUT, exist_ok=True)

M1, M2 = [-5., 0.], [0., 5.]
TEST_FRAC = 0.3
C = 1.0


def make_data(m1, m2, n_per=200, test_frac=TEST_FRAC, seed=0, cov_scale=1.0):
    return split_gaussian_data(m1, m2, n_per, test_frac, seed, cov_scale)


def decision_fn(model, kind):
    if kind == "primal":
        w, b = model["w"], model["b"]
        return lambda Xt: Xt @ w + b
    return model["decision"]


def main(m1, m2, tag):
    Xtr, ytr, Xte, yte = make_data(m1, m2)
    print("每类 200 个，均值", m1, "和", m2)
    print("C =", C)
    print("训练", len(ytr), "个，测试", len(yte), "个")
    models = [
        ("Primal-SVM", primal_svm(Xtr, ytr, C=C), "primal"),
        ("Dual-SVM", dual_svm(Xtr, ytr, C=C, kernel="linear"), "linear"),
        ("Kernel-SVM(poly4)", dual_svm(Xtr, ytr, C=C, kernel="poly", degree=4), "poly4"),
        ("Kernel-SVM(rbf)", dual_svm(Xtr, ytr, C=C, kernel="rbf", gamma=0.1), "rbf"),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(13, 12))
    xx, yy = np.meshgrid(np.linspace(Xtr[:, 0].min() - 1, Xtr[:, 0].max() + 1, 200),
                         np.linspace(Xtr[:, 1].min() - 1, Xtr[:, 1].max() + 1, 200))
    grid = np.c_[xx.ravel(), yy.ravel()]
    for ax, (name, mdl, kind) in zip(axes.ravel(), models):
        dec = decision_fn(mdl, kind)
        atr = float(np.mean(np.sign(dec(Xtr)) == ytr))
        ate = float(np.mean(np.sign(dec(Xte)) == yte))
        print()
        print(name, f"训练 {atr:.2%}，测试 {ate:.2%}")
        if kind != "primal":
            sv = mdl["sv"]
            print("支撑向量", len(sv), "个，下标", sv.tolist())
            alpha = mdl["alpha"]
            g_all = dec(Xtr)
            on_b = np.abs(np.abs(g_all) - 1) < 0.05          # 几何上落在间隔面上
            sv_mask = alpha > TOL
            print("间隔面附近有", on_b.sum(), "个点，α 接近零的点下标",
                  np.where(on_b & ~sv_mask)[0].tolist())
            print("α=C 的有", np.sum(alpha >= C - 1e-6), "个")
            print("0<α<C 的有", np.sum((alpha > 1e-4) & (alpha < C - 1e-4)), "个")
        for c, mk in ((1, "o"), (-1, "^")):
            mtr = ytr == c
            ax.scatter(Xtr[mtr, 0], Xtr[mtr, 1], marker=mk, s=30,
                       edgecolors="k", linewidths=.3, label="训练 类%+d" % c)
            mte = yte == c
            ax.scatter(Xte[mte, 0], Xte[mte, 1], marker=mk, s=30, alpha=.4,
                       edgecolors="k", linewidths=.3, label="测试 类%+d" % c)
        g = dec(grid).reshape(xx.shape)
        ax.contour(xx, yy, g, levels=[0], colors="r", linewidths=2)
        ax.contour(xx, yy, g, levels=[-1, 1], colors="b", linestyles="--", linewidths=1)
        if kind != "primal":
            sv = mdl["sv"]
            ax.scatter(Xtr[sv, 0], Xtr[sv, 1], s=160, facecolors="none",
                       edgecolors="m", linewidths=1.6, label="支撑向量")
        ax.set_title("%s | 训练 %.1f%% 测试 %.1f%%" % (name, atr * 100, ate * 100))
        ax.legend(fontsize=7, loc="upper right")
        ax.grid(alpha=.3)
    fig.suptitle("L5 %s：四种 SVM 的分类面(红实线)、间隔面 g=±1(蓝虚线) 与支撑向量" % tag)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "L5_%s_SVM对比.png" % tag), dpi=150)
    plt.close(fig)
    print()
    print(f"图在 results/L5_{tag}_SVM对比.png。看红色分类面、蓝色间隔面和圈起来的支撑向量。")
    print("自由支撑向量在间隔面上。按 ||g|-1|<0.05 找附近的点时，也会数到 α 接近零的点。")


if __name__ == "__main__":
    main(M1, M2, "编程2")
