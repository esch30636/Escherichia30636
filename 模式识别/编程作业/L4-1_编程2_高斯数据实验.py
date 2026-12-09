"""在两组二维高斯样本上画出 Fisher 投影方向、分类阈值和投影直方图。"""

import os
from importlib import import_module
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from gaussian_data import make_data

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
# 文件名带连字符，用模块名字符串导入。
fisher = import_module("L4-1_编程1_Fisher线性判别")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
os.makedirs(OUT, exist_ok=True)

M1, M2 = [-5., 0.], [0., 5.]


def main(m1, m2, tag):
    Xtr, ytr, Xte, yte = make_data(m1, m2)
    w, y0, (m1p, m2p) = fisher.fisher_lda(Xtr, ytr)
    atr = float(np.mean(fisher.predict(w, y0, Xtr) == ytr))
    ate = float(np.mean(fisher.predict(w, y0, Xte) == yte))
    print("每类 200 个，两类均值", m1, "和", m2)
    print(len(ytr), "个用来训练，留", len(yte), "个测试")
    print("Fisher 方向", np.round(w, 4), "阈值", round(y0, 4))
    print("两类投影的均值", round(m1p, 3), round(m2p, 3))
    print(f"训练对了 {atr:.2%}，测试对了 {ate:.2%}")

    fig, axes = plt.subplots(1, 2, figsize=(13, 5.6),
                             gridspec_kw={"width_ratios": [1.4, 1]})
    ax = axes[0]
    for split, Xs, ys, alpha in (("训练", Xtr, ytr, 1.0), ("测试", Xte, yte, 0.45)):
        for c, mk in ((1, "o"), (-1, "^")):
            m = ys == c
            ax.scatter(Xs[m, 0], Xs[m, 1], marker=mk, s=35, alpha=alpha,
                       edgecolors="k", linewidths=.3, label="%s集 类%+d" % (split, c))
    center = Xtr.mean(0)
    arrow_tip = center + 3.0 * w
    ax.annotate("", xy=arrow_tip, xytext=center,
                arrowprops=dict(arrowstyle="-|>", color="r", lw=2))
    ax.text(*arrow_tip, " w", color="r", fontsize=12)
    # 先把中心投到阈值线上，再沿垂直于 w 的方向画线。
    tangent = np.array([-w[1], w[0]])
    x0 = center + (y0 - center @ w) * w
    t = np.linspace(-8, 8, 2)
    ax.plot(x0[0] + t * tangent[0], x0[1] + t * tangent[1], "g--", lw=2,
            label="分类阈值 w·x=y0")
    ax.set_xlabel("x1")
    ax.set_ylabel("x2")
    ax.set_title("L4-1 %s：数据、最佳投影向量与分类阈值" % tag)
    ax.legend(fontsize=8)
    ax.grid(alpha=.3)

    ax = axes[1]
    ptr, pte = Xtr @ w, Xte @ w
    bins = np.linspace(min(ptr.min(), pte.min()) - .5, max(ptr.max(), pte.max()) + .5, 40)
    for c, col in ((1, "tab:blue"), (-1, "tab:orange")):
        ax.hist(ptr[ytr == c], bins=bins, alpha=.55, color=col, label="训练 类%+d" % c)
    ax.axvline(y0, color="g", ls="--", lw=2, label="阈值 y0=%.2f" % y0)
    ax.axvline(m1p, color="tab:blue", ls=":", lw=1)
    ax.axvline(m2p, color="tab:orange", ls=":", lw=1)
    ax.set_xlabel("投影 y = w·x")
    ax.set_ylabel("频数")
    ax.set_title("训练样本的一维投影")
    ax.legend(fontsize=8)
    ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "L4-1_%s_Fisher实验.png" % tag), dpi=150)
    plt.close(fig)
    print(f"投影图画在 results/L4-1_{tag}_Fisher实验.png")


if __name__ == "__main__":
    main(M1, M2, "编程2")
