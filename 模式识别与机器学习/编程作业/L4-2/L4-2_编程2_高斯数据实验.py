"""L4-2 编程2：逻辑斯蒂回归实验，含测试集逐样本概率、分类面、损失曲线和超参数讨论。"""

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
LR, EPOCHS, BATCH = 0.5, 200, None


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


def stable_ce(z):
    return np.log1p(np.exp(-np.abs(z))) + np.clip(-z, 0, None)


def logistic_gd(X, y, lr=LR, epochs=EPOCHS, batch_size=BATCH, seed=0):
    rng = np.random.default_rng(seed)
    X_aug = np.hstack([np.ones((len(X), 1)), X])
    n = len(y)
    batch = n if batch_size is None else min(batch_size, n)
    w = np.zeros(3)
    history = []
    for _ in range(epochs):
        order = rng.permutation(n)
        total = 0.0
        for start in range(0, n, batch):
            idx = order[start:start + batch]
            z = y[idx] * (X_aug[idx] @ w)
            grad = -(X_aug[idx].T @ (y[idx] * (1.0 - 1.0 / (1.0 + np.exp(-z))))) / len(idx)
            w = w - lr * grad
            total += stable_ce(z).sum()
        history.append(total / n)
    return w, history


def prob_pos(w, X):
    X_aug = np.hstack([np.ones((len(X), 1)), X])
    return 1.0 / (1.0 + np.exp(-(X_aug @ w)))


def predict(w, X):
    return np.where(prob_pos(w, X) >= 0.5, 1.0, -1.0)


def accuracy(w, X, y):
    return float(np.mean(predict(w, X) == y))


if __name__ == "__main__":
    X_train, y_train, X_test, y_test = make_data(M1, M2)
    w, history = logistic_gd(X_train, y_train)
    print("数据：每类 200，训练 %d / 测试 %d (lr=%s, epochs=%d, batch=%s)"
          % (len(y_train), len(y_test), LR, EPOCHS, BATCH or "全批量"))
    print("w =", np.round(w, 4))
    print("训练 %.2f%% | 测试 %.2f%% | 终值损失 %.5f"
          % (accuracy(w, X_train, y_train) * 100, accuracy(w, X_test, y_test) * 100,
             history[-1]))

    p = prob_pos(w, X_test)
    lines = ["样本序号, x1, x2, 真实标签, 预测标签, P(y=+1|x), P(y=-1|x)"]
    pred = predict(w, X_test)
    for i in range(len(X_test)):
        lines.append("%d, %.4f, %.4f, %+d, %+d, %.6f, %.6f"
                     % (i + 1, X_test[i, 0], X_test[i, 1], y_test[i], int(pred[i]),
                        p[i], 1 - p[i]))
    with open(os.path.join(OUT, "L4-2_编程2_测试集概率.csv"), "w", encoding="utf-8-sig") as fh:
        fh.write("\n".join(lines))
    print("测试集逐样本概率已存 results/L4-2_编程2_测试集概率.csv，前 3 行：")
    for line in lines[1:4]:
        print("   ", line)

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
    ax.set_xlabel("x1"); ax.set_ylabel("x2"); ax.set_title("L4-2 编程2：分类面")
    ax.legend(fontsize=8); ax.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "L4-2_编程2_分类面.png"), dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 4.5))
    ax.plot(range(1, len(history) + 1), history, lw=1.5)
    ax.set_xlabel("epoch"); ax.set_ylabel("交叉熵损失")
    ax.set_title("L4-2 编程2：损失曲线 (lr=%s)" % LR)
    ax.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "L4-2_编程2_损失曲线.png"), dpi=150)
    plt.close(fig)
    print("图已保存到 results 文件夹")

    print("\n== (f) 超参数与数据因素 ==")
    cfgs = [("基准", {}), ("lr=0.05", dict(lr=0.05)), ("lr=2.0", dict(lr=2.0)),
            ("batch=16", dict(batch_size=16)), ("batch=1", dict(batch_size=1)),
            ("epochs=20", dict(epochs=20)), ("每类50", dict(n_per=50)),
            ("每类800", dict(n_per=800)), ("协方差4*I", dict(cov_scale=4.0)),
            ("均值重叠", dict(m1=[1., 0.], m2=[0., 1.]))]
    for name, kw in cfgs:
        m1 = kw.pop("m1", M1)
        m2 = kw.pop("m2", M2)
        Xtr, ytr, Xte, yte = make_data(m1, m2, n_per=kw.pop("n_per", 200),
                                       cov_scale=kw.pop("cov_scale", 1.0))
        ww, hh = logistic_gd(Xtr, ytr, epochs=kw.pop("epochs", EPOCHS), **kw)
        print("%-12s 训练 %.1f%% / 测试 %.1f%% | 损失 %.4f"
              % (name, accuracy(ww, Xtr, ytr) * 100, accuracy(ww, Xte, yte) * 100, hh[-1]))
    print("讨论：本题两类离得远，lr 和 epoch 主要影响终值损失而非正确率；"
          "协方差变大或均值靠近后两类重叠，正确率降到贝叶斯上限附近，"
          "概率输出也更接近 0.5。")
