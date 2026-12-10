"""L3 编程4：改学习率、batch size、epoch 数、样本数、分布，讨论梯度下降的表现。"""

import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
os.makedirs(OUT, exist_ok=True)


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


def lstsq_gd(X, y, lr=0.05, epochs=200, batch_size=None, seed=0):
    rng = np.random.default_rng(seed)
    X_aug = np.hstack([np.ones((len(X), 1)), X])
    n = len(y)
    batch = n if batch_size is None else min(batch_size, n)
    w = np.zeros(3)
    history = []
    for _ in range(epochs):
        order = rng.permutation(n)
        for start in range(0, n, batch):
            idx = order[start:start + batch]
            error = X_aug[idx] @ w - y[idx]
            grad = (2.0 / len(idx)) * (X_aug[idx].T @ error)
            w = w - lr * grad
        history.append(float(np.mean((X_aug @ w - y) ** 2)))
    return w, history


def accuracy(w, X, y):
    X_aug = np.hstack([np.ones((len(X), 1)), X])
    return float(np.mean(np.sign(X_aug @ w) == y))


def bench(tag, lr=0.05, epochs=200, batch=None, n_per=200, cov=1.0, m1=None, m2=None):
    m1 = m1 or [-5., 0.]
    m2 = m2 or [0., 5.]
    X_train, y_train, X_test, y_test = make_data(m1, m2, n_per=n_per, cov_scale=cov)
    w_p = lstsq_pinv(X_train, y_train)
    w_g, history = lstsq_gd(X_train, y_train, lr=lr, epochs=epochs, batch_size=batch)
    return dict(tag=tag,
                acc_p=(accuracy(w_p, X_train, y_train), accuracy(w_p, X_test, y_test)),
                acc_g=(accuracy(w_g, X_train, y_train), accuracy(w_g, X_test, y_test)),
                loss_end=history[-1], history=history)


def show(rows, title):
    print("\n== %s ==" % title)
    print("%-16s | %-16s | %-16s | %s"
          % ("配置", "广义逆 训/测", "梯度下降 训/测", "GD 终值损失"))
    for r in rows:
        print("%-16s | %5.1f%% / %5.1f%%  | %5.1f%% / %5.1f%%  | %.3e"
              % (r["tag"], r["acc_p"][0] * 100, r["acc_p"][1] * 100,
                 r["acc_g"][0] * 100, r["acc_g"][1] * 100, r["loss_end"]))
    return rows


if __name__ == "__main__":
    r1 = show([bench("lr=%.3f" % lr, lr=lr) for lr in (0.001, 0.01, 0.05, 0.2, 0.6)],
              "实验1 学习率")
    r2 = show([bench("batch=%s" % b, batch=None if b == "full" else int(b))
               for b in ("1", "16", "64", "full")], "实验2 batch size")
    r3 = show([bench("epoch=%d" % e, epochs=e) for e in (10, 50, 200, 800)],
              "实验3 epoch 数")
    r4 = show([bench("每类%d" % n, n_per=n) for n in (50, 200, 800)], "实验4 样本数量")
    r5 = show([bench("协方差=%d*I" % c, cov=c) for c in (1, 9)], "实验5 分布重叠度")

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.2))
    for r in r1:
        axes[0].plot(range(1, len(r["history"]) + 1), r["history"], label=r["tag"])
    axes[0].set_yscale("log"); axes[0].set_title("学习率的影响")
    axes[0].set_xlabel("epoch"); axes[0].set_ylabel("损失")
    axes[0].legend(); axes[0].grid(alpha=.3, which="both")
    for r in r2:
        axes[1].plot(range(1, len(r["history"]) + 1), r["history"], label=r["tag"])
    axes[1].set_yscale("log"); axes[1].set_title("batch size 的影响")
    axes[1].set_xlabel("epoch"); axes[1].legend(); axes[1].grid(alpha=.3, which="both")
    for r in r3:
        axes[2].plot(range(1, len(r["history"]) + 1), r["history"], label=r["tag"])
    axes[2].set_yscale("log"); axes[2].set_title("epoch 数的影响")
    axes[2].set_xlabel("epoch"); axes[2].legend(); axes[2].grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "L3_编程4_超参数讨论.png"), dpi=150)
    plt.close(fig)
    print("\n图已保存: results/L3_编程4_超参数讨论.png")
    print("讨论：lr 太小收敛慢、太大震荡发散；batch=1 毛刺多但前期快，全批量平滑；"
          "epoch 够了 GD 就贴上广义逆解；样本越多越稳；协方差 9*I 时数据尺度变大，"
          "固定 lr=0.05 的 GD 发散，而广义逆不受影响，说明 lr 要和数据尺度匹配。")
