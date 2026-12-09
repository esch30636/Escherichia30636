"""用线性 Softmax 分类 MNIST，记录每轮损失和正确率，展示十个测试样本。"""

import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from mnist_loader import load_mnist

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
os.makedirs(OUT, exist_ok=True)

BATCH, EPOCHS, LR, SEED = 256, 10, 0.1, 0


def main():
    Xtr, ytr, Xte, yte = load_mnist()
    n_tr, n_te = len(ytr), len(yte)
    Xtr_f = Xtr.reshape(n_tr, -1)
    Xte_f = Xte.reshape(n_te, -1)
    Xa_tr = np.hstack([Xtr_f, np.ones((n_tr, 1), np.float32)])
    Xa_te = np.hstack([Xte_f, np.ones((n_te, 1), np.float32)])
    rng = np.random.default_rng(SEED)
    W = rng.normal(0.0, 0.01, (Xa_tr.shape[1], 10))
    Y = np.zeros((n_tr, 10))
    Y[np.arange(n_tr), ytr] = 1

    loss_curve, tr_acc_curve, te_acc_curve = [], [], []
    for ep in range(1, EPOCHS + 1):
        perm = rng.permutation(n_tr)
        tot, cnt = 0.0, 0
        for s in range(0, n_tr, BATCH):
            idx = perm[s:s + BATCH]
            X_batch = Xa_tr[idx]
            probs = softmax_prob(W, X_batch)
            tot += -np.log(probs[np.arange(len(idx)), ytr[idx]] + 1e-12).sum()
            cnt += len(idx)
            W -= LR * (X_batch.T @ (probs - Y[idx])) / len(idx)
        loss_curve.append(tot / cnt)
        tr_acc_curve.append(float(np.mean(predict(W, Xa_tr) == ytr)))
        te_acc_curve.append(float(np.mean(predict(W, Xa_te) == yte)))
        print(f"第 {ep} 轮 loss {loss_curve[-1]:.4f}，"
              f"训练对了 {tr_acc_curve[-1]:.2%}，测试对了 {te_acc_curve[-1]:.2%}")

    te_acc = te_acc_curve[-1]
    print(f"最后在测试集上分对 {round(te_acc * n_te)}/{n_te} 张，正确率 {te_acc:.2%}")

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.2))
    axes[0].plot(range(1, EPOCHS + 1), loss_curve, "o-")
    axes[0].set_title("训练损失")
    axes[0].set_xlabel("epoch")
    axes[0].grid(alpha=.3)
    axes[1].plot(range(1, EPOCHS + 1), np.array(tr_acc_curve) * 100, "o-", label="训练集")
    axes[1].plot(range(1, EPOCHS + 1), np.array(te_acc_curve) * 100, "s-", label="测试集")
    axes[1].set_title("分类精度")
    axes[1].set_xlabel("epoch")
    axes[1].set_ylabel("%")
    axes[1].legend()
    axes[1].grid(alpha=.3)
    rng2 = np.random.default_rng(1)
    pick = rng2.choice(n_te, 10, replace=False)
    sample_probs = softmax_prob(W, Xa_te[pick])
    yp = sample_probs.argmax(1)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "L6_编程2_曲线.png"), dpi=150)
    plt.close(fig)

    fig, axes = plt.subplots(2, 5, figsize=(12, 5.2))
    for k, (ax, i) in enumerate(zip(axes.ravel(), pick)):
        ax.imshow(Xte[i], cmap="gray")
        ax.set_title("真 %d / 判 %d (p=%.2f)" % (yte[i], yp[k], sample_probs[k, yp[k]]),
                     fontsize=9, color="k" if yp[k] == yte[i] else "r")
        ax.axis("off")
    fig.suptitle("L6 编程2：测试集随机 10 样本的 Softmax 分类结果")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "L6_编程2_随机10样本.png"), dpi=150)
    plt.close(fig)
    print("图在 results/L6_编程2_曲线.png 和 results/L6_编程2_随机10样本.png")


def softmax_prob(W, Xa):
    scores = Xa @ W
    exp_scores = np.exp(scores - scores.max(1, keepdims=True))
    return exp_scores / exp_scores.sum(1, keepdims=True)


def predict(W, Xa):
    return softmax_prob(W, Xa).argmax(1)


if __name__ == "__main__":
    main()
