"""逻辑斯蒂回归的高斯数据实验，另存测试集中每个样本的两类概率。"""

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
logistic = import_module("L4-2_编程1_逻辑斯蒂回归")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
os.makedirs(OUT, exist_ok=True)

M1, M2 = [-5., 0.], [0., 5.]
LR, EPOCHS, BATCH = 0.5, 200, None          # 超参数自定


def acc(w, X, y):
    return float(np.mean(logistic.predict(w, X) == y))


def main(m1, m2, tag):
    Xtr, ytr, Xte, yte = make_data(m1, m2)
    w, hist = logistic.logistic_gd(Xtr, ytr, lr=LR, epochs=EPOCHS, batch_size=BATCH)
    print("每类 200 个，两个均值是", m1, m2)
    print("训练", len(ytr), "个，测试", len(yte), "个")
    print("lr", LR, "共", EPOCHS, "轮，batch =", BATCH or "全批量")
    print("分类面的 b、w1、w2", np.array2string(w, precision=4))
    print(f"训练 {acc(w, Xtr, ytr):.2%}，测试 {acc(w, Xte, yte):.2%}")
    print("最后的损失", round(hist[-1], 5))

    positive_probs = logistic.prob_pos(w, Xte)
    labels = logistic.predict(w, Xte)
    rows = ["样本序号, x1, x2, 真实标签, 预测标签, P(y=+1|x), P(y=-1|x)"]
    for i, ((x1, x2), actual, predicted, p) in enumerate(zip(Xte, yte, labels, positive_probs), 1):
        rows.append("%d, %.4f, %.4f, %+d, %+d, %.6f, %.6f"
                    % (i, x1, x2, actual, predicted, p, 1 - p))
    csv_path = os.path.join(OUT, "L4-2_%s_测试集概率.csv" % tag)
    with open(csv_path, "w", encoding="utf-8-sig") as fh:
        fh.write("\n".join(rows))
    print(f"所有测试点的概率在 results/L4-2_{tag}_测试集概率.csv")
    print("先看前 5 个点")
    for r in rows[1:6]:
        print(r)

    # (d) 数据 + 分类面
    fig, ax = plt.subplots(figsize=(7, 6))
    for split, Xs, ys, alpha in (("训练", Xtr, ytr, 1.0), ("测试", Xte, yte, 0.45)):
        for c, mk in ((1, "o"), (-1, "^")):
            m = ys == c
            ax.scatter(Xs[m, 0], Xs[m, 1], marker=mk, s=35, alpha=alpha,
                       edgecolors="k", linewidths=.3, label="%s集 类%+d" % (split, c))
    xs = np.linspace(Xtr[:, 0].min() - 1, Xtr[:, 0].max() + 1, 100)
    if abs(w[2]) > 1e-12:
        ax.plot(xs, -(w[0] + w[1] * xs) / w[2], "r-", lw=2, label="分类面 w·x=0")
    ax.set_xlabel("x1")
    ax.set_ylabel("x2")
    ax.set_title("L4-2 %s：Logistic 回归分类面" % tag)
    ax.legend(fontsize=8)
    ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "L4-2_%s_分类面.png" % tag), dpi=150)
    plt.close(fig)

    # (e) 损失曲线
    fig, ax = plt.subplots(figsize=(6, 4.5))
    ax.plot(range(1, len(hist) + 1), hist, lw=1.5)
    ax.set_xlabel("epoch")
    ax.set_ylabel("交叉熵损失")
    ax.set_title("L4-2 %s：损失随 epoch 变化 (lr=%s)" % (tag, LR))
    ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "L4-2_%s_损失曲线.png" % tag), dpi=150)
    plt.close(fig)
    print(f"分类面和损失曲线在 results 里，文件名以 L4-2_{tag} 开头")
    return w


if __name__ == "__main__":
    main(M1, M2, "编程2")

    # (f) 超参数/样本量/分布讨论
    print()
    print("再换几组设置跑一下")
    cfgs = [
        ("基准 lr=0.5 全批量 200ep", dict(lr=0.5)),
        ("lr=0.05", dict(lr=0.05)),
        ("lr=2.0", dict(lr=2.0)),
        ("batch=16", dict(lr=0.5, batch_size=16)),
        ("batch=1", dict(lr=0.5, batch_size=1)),
        ("epochs=20", dict(lr=0.5, epochs=20)),
        ("每类 50 样本", dict(lr=0.5, n_per=50)),
        ("每类 800 样本", dict(lr=0.5, n_per=800)),
        ("协方差 4*I（更分散）", dict(lr=0.5, cov_scale=4.0)),
        ("均值重叠 ([1,0],[0,1])", dict(lr=0.5, m1=[1., 0.], m2=[0., 1.])),
    ]
    for name, kw in cfgs:
        m1 = kw.pop("m1", M1)
        m2 = kw.pop("m2", M2)
        Xtr, ytr, Xte, yte = make_data(m1, m2, n_per=kw.pop("n_per", 200),
                                       cov_scale=kw.pop("cov_scale", 1.0))
        w, hist = logistic.logistic_gd(Xtr, ytr, epochs=kw.pop("epochs", EPOCHS), **kw)
        print(name, f"训练 {acc(w, Xtr, ytr):.1%}，测试 {acc(w, Xte, yte):.1%}，loss {hist[-1]:.4f}")
    print()
    print("这批数据好分，改 lr、batch 和轮数后测试仍全对，主要是 loss 有变化。")
    print("lr=0.05 或只跑 20 轮时 loss 偏高。lr 加大或 batch 改小时，这次跑出的 loss 更低。")
    print("改样本数也能全对。样本散开之后掉到 93.8%，把两个均值拉近后掉到 72.5%。")
