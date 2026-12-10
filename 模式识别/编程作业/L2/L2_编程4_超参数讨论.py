"""L2 编程4：改超参数、样本数、样本分布，对比 PLA 和 Pocket。"""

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


def run_pla_or_pocket(X, y, max_iter=1000, seed=0, use_pocket=False, pick="random"):
    rng = np.random.default_rng(seed)
    X_aug = np.hstack([np.ones((len(X), 1)), X])
    w = np.zeros(3)

    def count_wrong(w_now):
        return int(np.sum(y * (X_aug @ w_now) <= 0))

    best_w, best_wrong = w.copy(), count_wrong(w)
    for t in range(max_iter):
        wrong = np.flatnonzero(y * (X_aug @ w) <= 0)
        if wrong.size == 0:
            return w, t, True
        n = int(rng.choice(wrong)) if pick == "random" else int(wrong[0])
        w = w + y[n] * X_aug[n]
        if use_pocket:
            now_wrong = count_wrong(w)
            if now_wrong < best_wrong:
                best_w, best_wrong = w.copy(), now_wrong
    return (best_w if use_pocket else w), max_iter, False


def accuracy(w, X, y):
    X_aug = np.hstack([np.ones((len(X), 1)), X])
    return float(np.mean(np.sign(X_aug @ w) == y))


def bench(tag, **kw):
    m1 = kw.pop("m1", [-5., 0.])
    m2 = kw.pop("m2", [0., 5.])
    max_iter = kw.pop("max_iter", 1000)
    pick = kw.pop("pick", "random")
    X_train, y_train, X_test, y_test = make_data(m1, m2, **kw)
    row = {"配置": tag}
    for name, use_pocket in (("PLA", False), ("Pocket", True)):
        w, times, converged = run_pla_or_pocket(X_train, y_train, max_iter=max_iter,
                                                use_pocket=use_pocket, pick=pick)
        row[name] = (accuracy(w, X_train, y_train), accuracy(w, X_test, y_test),
                     times, converged)
    return row


def show(rows, title):
    print("\n== %s ==" % title)
    print("%-24s | %-26s | %s" % ("配置", "PLA 训练/测试, 次数, 收敛",
                                  "Pocket 训练/测试, 次数, 收敛"))
    for row in rows:
        def fmt(v):
            return "%.1f%%/%.1f%%, %4d, %s" % (v[0] * 100, v[1] * 100, v[2],
                                               "是" if v[3] else "否")
        print("%-24s | %-26s | %s" % (row["配置"], fmt(row["PLA"]), fmt(row["Pocket"])))
    return rows


if __name__ == "__main__":
    r1 = show([bench("max_iter=%d" % mi, max_iter=mi) for mi in (5, 20, 100, 1000)],
              "实验1 最多修正次数")
    r2 = show([bench("每类样本=%d" % n, n_per=n) for n in (20, 50, 100, 200, 400)],
              "实验2 每类样本数")
    r3 = show([bench("协方差=%.2f*I" % c, cov_scale=c) for c in (0.25, 1, 4, 9)],
              "实验3 协方差大小")
    r4 = show([bench("均值 远离"), bench("均值 重叠", m1=[1., 0.], m2=[0., 1.])],
              "实验4 均值对")
    r5 = show([bench("选样=随机"), bench("选样=按序第一个", pick="first")],
              "实验5 挑错分样本的方式")

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    ns = [20, 50, 100, 200, 400]
    for name in ("PLA", "Pocket"):
        axes[0].plot(ns, [row[name][1] for row in r2], "o-", label=name)
    axes[0].set_xlabel("每类样本数"); axes[0].set_ylabel("测试正确率")
    axes[0].set_title("样本数量的影响"); axes[0].grid(alpha=.3); axes[0].legend()
    cs = [0.25, 1, 4, 9]
    for name in ("PLA", "Pocket"):
        axes[1].plot(cs, [row[name][1] for row in r3], "s-", label=name)
    axes[1].set_xlabel("协方差缩放 c"); axes[1].set_ylabel("测试正确率")
    axes[1].set_title("分布离散度的影响"); axes[1].grid(alpha=.3); axes[1].legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "L2_编程4_超参数讨论.png"), dpi=150)
    plt.close(fig)
    print("\n图已保存: results/L2_编程4_超参数讨论.png")
    print("讨论：两类可分时 PLA 几步收敛、与 Pocket 相同；协方差变大或均值靠近后"
          "线性不可分，PLA 跑满上限且震荡，Pocket 保留错分最少的权向量，测试正确率"
          "不低于 PLA 并趋向贝叶斯上限；样本数只影响稳定性；选样方式只影响收敛步数。")
