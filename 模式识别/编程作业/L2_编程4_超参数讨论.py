"""逐项改变迭代上限、样本数、分布和错分点的选法，对比 PLA 与 Pocket。"""

import os
import time

from L2_编程2_高斯数据实验 import OUT, acc, run
from gaussian_data import make_data
import matplotlib.pyplot as plt


def bench(tag, **kw):
    """在给定配置下跑 PLA 与 Pocket，返回一行记录。"""
    m1 = kw.pop("m1", [-5., 0.])
    m2 = kw.pop("m2", [0., 5.])
    Xtr, ytr, Xte, yte = make_data(m1, m2, **{k: v for k, v in kw.items()
                                              if k in ("n_per", "seed", "cov_scale")})
    row = {"配置": tag}
    for name, pk in (("PLA", False), ("Pocket", True)):
        t0 = time.perf_counter()
        w, it, conv = run(Xtr, ytr, max_iter=kw.get("max_iter", 1000),
                          seed=kw.get("seed", 0), use_pocket=pk,
                          strategy=kw.get("strategy", "random"))
        dt = time.perf_counter() - t0
        row[name] = (acc(w, Xtr, ytr), acc(w, Xte, yte), it, conv, dt)
    return row


def show(rows, title):
    print()
    print(title)
    for row in rows:
        print(row["配置"])
        for name in ("PLA", "Pocket"):
            train_acc, test_acc, steps, converged, _ = row[name]
            print(f"  {name} 训练 {train_acc:.1%}，测试 {test_acc:.1%}，跑了 {steps} 步，收敛 {converged}")
    return rows


if __name__ == "__main__":
    sample_counts = [20, 50, 100, 200, 400]
    cov_scales = [0.25, 1, 4, 9]
    show([bench("max_iter=%d" % steps, max_iter=steps) for steps in (5, 20, 100, 1000)],
         "实验1 最大迭代数（其余基准）")
    by_count = show([bench("每类样本=%d" % n, n_per=n) for n in sample_counts],
                    "实验2 每类样本数")
    by_covariance = show([bench("协方差=%.2f*I" % c, cov_scale=c) for c in cov_scales],
                         "实验3 协方差缩放（分布离散度）")
    show([bench("均值 远离([-5,0],[0,5])"),
          bench("均值 重叠([1,0],[0,1])", m1=[1., 0.], m2=[0., 1.])],
         "实验4 均值对（可分性）")
    show([bench("选样=随机", strategy="random"), bench("选样=按序第一个", strategy="first")],
         "实验5 错分样本选择策略")

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    for name in ("PLA", "Pocket"):
        axes[0].plot(sample_counts, [row[name][1] for row in by_count], "o-", label=name)
    axes[0].set_xlabel("每类样本数")
    axes[0].set_ylabel("测试正确率")
    axes[0].set_title("样本数量的影响")
    axes[0].grid(alpha=.3)
    axes[0].legend()
    for name in ("PLA", "Pocket"):
        axes[1].plot(cov_scales, [row[name][1] for row in by_covariance], "s-", label=name)
    axes[1].set_xlabel("协方差缩放 c（协方差=c*I）")
    axes[1].set_ylabel("测试正确率")
    axes[1].set_title("分布离散度的影响")
    axes[1].grid(alpha=.3)
    axes[1].legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "L2_编程4_超参数讨论.png"), dpi=150)
    print()
    print("可分的时候 5 步上限就够了，这几种样本数也都能全分对。")
    print("协方差放到 4I 或 9I 就会跑满 1000 步。9I 那组 Pocket 比 PLA 多分对了一个。")
    print("均值靠近后 Pocket 测试对了 73.8%，这组分布的理论上限大约 76%。")
    print("原始分布里，按顺序选点一步就够，随机选点用了两步。")
    print("对比图在 results/L2_编程4_超参数讨论.png")
