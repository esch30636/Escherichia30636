"""L3 编程2：高斯数据上用广义逆和梯度下降做分类，画分类面和损失曲线。"""

import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
os.makedirs(OUT, exist_ok=True)

LR, EPOCHS = 0.05, 300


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


def lstsq_pinv(X, y):
    X_aug = np.hstack([np.ones((len(X), 1)), X])
    return np.linalg.pinv(X_aug) @ y


def lstsq_gd(X, y, lr=LR, epochs=EPOCHS, seed=0):
    X_aug = np.hstack([np.ones((len(X), 1)), X])
    n = len(y)
    w = np.zeros(3)
    history = []
    for _ in range(epochs):
        error = X_aug @ w - y
        grad = (2.0 / n) * (X_aug.T @ error)
        w = w - lr * grad
        history.append(float(np.mean((X_aug @ w - y) ** 2)))
    return w, history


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


def main(m1, m2, tag):
    X_train, y_train, X_test, y_test = make_data(m1, m2)
    print("数据：每类 200 个，训练 %d / 测试 %d，均值 %s 和 %s"
          % (len(y_train), len(y_test), m1, m2))
    w_pinv = lstsq_pinv(X_train, y_train)
    w_gd, history = lstsq_gd(X_train, y_train)
    for name, w in (("广义逆", w_pinv), ("梯度下降", w_gd)):
        print("%s：训练 %.2f%% | 测试 %.2f%% | w = %s"
              % (name, accuracy(w, X_train, y_train) * 100,
                 accuracy(w, X_test, y_test) * 100, np.round(w, 4)))
        draw(w, X_train, y_train, X_test, y_test, "L3 %s：%s 分类面" % (tag, name),
             os.path.join(OUT, "L3_%s_%s_分类面.png" % (tag, name)))
    fig, ax = plt.subplots(figsize=(6, 4.5))
    ax.plot(range(1, len(history) + 1), history, lw=1.5)
    ax.set_yscale("log")
    ax.set_xlabel("epoch"); ax.set_ylabel("损失")
    ax.set_title("L3 %s：梯度下降损失曲线 (lr=%.2f)" % (tag, LR))
    ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "L3_%s_损失曲线.png" % tag), dpi=150)
    plt.close(fig)
    print("图已保存到 results 文件夹")


if __name__ == "__main__":
    main([-5., 0.], [0., 5.], "编程2")
