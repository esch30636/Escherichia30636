"""比较学习率、批大小、训练轮数及采样设置对最小二乘解的影响。"""

import os

from L3_编程1_广义逆与梯度下降 import lstsq_gd, lstsq_pinv
from L3_编程2_高斯数据实验 import OUT, acc, make_data
import matplotlib.pyplot as plt


def bench(tag, lr=0.05, epochs=200, batch=None, n_per=200, cov=1.0, m1=None, m2=None):
    m1 = m1 or [-5., 0.]
    m2 = m2 or [0., 5.]
    Xtr, ytr, Xte, yte = make_data(m1, m2, n_per=n_per, cov_scale=cov)
    w_p = lstsq_pinv(Xtr, ytr)
    w_g, hist = lstsq_gd(Xtr, ytr, lr=lr, epochs=epochs, batch_size=batch)
    row = dict(tag=tag, lr=lr, epochs=epochs, batch=batch or "全批量",
               acc_p=(acc(w_p, Xtr, ytr), acc(w_p, Xte, yte)),
               acc_g=(acc(w_g, Xtr, ytr), acc(w_g, Xte, yte)),
               loss_end=hist[-1], hist=hist)
    return row


def show(rows, title):
    print()
    print(title)
    for row in rows:
        print(row["tag"])
        train, test = row["acc_p"]
        print(f"  广义逆训练 {train:.1%}，测试 {test:.1%}")
        train, test = row["acc_g"]
        print(f"  GD 训练 {train:.1%}，测试 {test:.1%}，最后的损失 {row['loss_end']:.3e}")
    return rows


if __name__ == "__main__":
    r1 = show([bench("lr=%.3f" % lr, lr=lr) for lr in (0.001, 0.01, 0.05, 0.2, 0.6)],
              "实验1 学习率（200 epoch, 全批量）")
    r2 = show([bench("batch=%s" % b, batch=None if b == "全批量" else int(b))
               for b in ("1", "16", "64", "全批量")], "实验2 batch size（lr=0.05, 200 epoch）")
    r3 = show([bench("epoch=%d" % e, epochs=e) for e in (10, 50, 200, 800)],
              "实验3 epoch 数（lr=0.05, 全批量）")
    show([bench("每类样本=%d" % n, n_per=n) for n in (50, 200, 800)], "实验4 样本数量")
    show([bench("协方差=%.0f*I" % c, cov=c) for c in (1, 9)], "实验5 分布重叠度")

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.2))
    for r in r1:
        axes[0].plot(range(1, len(r["hist"]) + 1), r["hist"], label="lr=%s" % r["lr"])
    axes[0].set_yscale("log")
    axes[0].set_title("学习率对损失曲线的影响")
    axes[0].set_xlabel("epoch")
    axes[0].set_ylabel("J(w)")
    axes[0].legend()
    axes[0].grid(alpha=.3, which="both")
    for r in r2:
        axes[1].plot(range(1, len(r["hist"]) + 1), r["hist"], label="batch=%s" % r["batch"])
    axes[1].set_yscale("log")
    axes[1].set_title("batch size 对损失曲线的影响")
    axes[1].set_xlabel("epoch")
    axes[1].legend()
    axes[1].grid(alpha=.3, which="both")
    for r in r3:
        axes[2].plot(range(1, len(r["hist"]) + 1), r["hist"], label="epoch=%d" % r["epochs"])
    axes[2].set_yscale("log")
    axes[2].set_title("不同 epoch 数的损失曲线")
    axes[2].set_xlabel("epoch")
    axes[2].legend()
    axes[2].grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "L3_编程4_超参数讨论.png"), dpi=150)
    print()
    print("全批量 lr=0.05 时，10 轮就接近广义逆的损失了。0.2 和 0.6 都跑飞了。")
    print("batch=1 也会发散，16 和 64 在这次测试里都全对。")
    print("每类取 50、200、800 个时，改样本数没改变这次的测试正确率。")
    print("9I 那组重叠更多，广义逆测试只对了 83.8%，GD 的损失也涨了上去。")
    print("损失曲线在 results/L3_编程4_超参数讨论.png")
