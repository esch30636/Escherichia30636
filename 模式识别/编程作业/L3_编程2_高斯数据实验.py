"""用最小二乘做二分类，比较广义逆与梯度下降得到的分类面。"""

import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from L3_编程1_广义逆与梯度下降 import lstsq_gd, lstsq_pinv
from gaussian_data import make_data

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
os.makedirs(OUT, exist_ok=True)

M1, M2 = [-5., 0.], [0., 5.]
LR, EPOCHS = 0.05, 300


def acc(w, X, y):
    Xa = np.hstack([np.ones((len(X), 1)), X])
    return float(np.mean(np.sign(Xa @ w) == y))


def draw(w, Xtr, ytr, Xte, yte, title, path):
    fig, ax = plt.subplots(figsize=(7, 6))
    for split, Xs, ys, alpha in (("训练", Xtr, ytr, 1.0), ("测试", Xte, yte, 0.45)):
        for c, mk in ((1, "o"), (-1, "^")):
            m = ys == c
            ax.scatter(Xs[m, 0], Xs[m, 1], marker=mk, s=35, alpha=alpha,
                       edgecolors="k", linewidths=.3, label="%s集 类%+d" % (split, c))
    xs = np.linspace(Xtr[:, 0].min() - 1, Xtr[:, 0].max() + 1, 100)
    if abs(w[2]) > 1e-12:
        ax.plot(xs, -(w[0] + w[1] * xs) / w[2], "r-", lw=2, label="分类面")
    ax.set_xlabel("x1")
    ax.set_ylabel("x2")
    ax.set_title(title)
    ax.legend(fontsize=8)
    ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main(m1, m2, tag):
    Xtr, ytr, Xte, yte = make_data(m1, m2)
    print("每类 200 个，两类均值", m1, "和", m2)
    print("训练", len(ytr), "个，测试", len(yte), "个")
    w_p = lstsq_pinv(Xtr, ytr)
    w_g, hist = lstsq_gd(Xtr, ytr, lr=LR, epochs=EPOCHS)

    for name, w in (("广义逆", w_p), ("梯度下降", w_g)):
        print(name, "w =", np.round(w, 4))
        print(f"训练和测试的正确率分别是 {acc(w, Xtr, ytr):.2%} 和 {acc(w, Xte, yte):.2%}")
        draw(w, Xtr, ytr, Xte, yte, "L3 %s：%s 分类面" % (tag, name),
             os.path.join(OUT, "L3_%s_%s_分类面.png" % (tag, name)))

    fig, ax = plt.subplots(figsize=(6, 4.5))
    ax.plot(range(1, len(hist) + 1), hist, lw=1.5)
    ax.set_yscale("log")
    ax.set_xlabel("epoch")
    ax.set_ylabel("损失 J(w)=mean((Xw-y)^2)")
    ax.set_title("L3 %s：梯度下降损失曲线 (lr=%.3f)" % (tag, LR))
    ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "L3_%s_损失曲线.png" % tag), dpi=150)
    plt.close(fig)
    print(f"分类面和损失曲线都在 results 里的 L3_{tag} 那几张图")


if __name__ == "__main__":
    main(M1, M2, "编程2")
