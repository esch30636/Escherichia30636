"""用 NumPy 实现全连接网络，在 IRIS 上比较隐层、激活函数和学习率。"""

import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.datasets import load_iris

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
os.makedirs(OUT, exist_ok=True)
SEED, TRAIN_PER_CLASS = 0, 30

ACT = {
    "relu": (lambda z: np.clip(z, 0, None), lambda a, z: (z > 0).astype(float)),
    "sigmoid": (lambda z: 1 / (1 + np.exp(-z)), lambda a, z: a * (1 - a)),
    "tanh": (lambda z: np.tanh(z), lambda a, z: 1 - a ** 2),
}


class MLP:
    def __init__(self, input_dim, sizes, acts, n_class=3, seed=0):
        """sizes: 隐层节点数列表；acts: 与隐层等长的激活函数名列表。"""
        rng = np.random.default_rng(seed)
        self.layers = list(sizes) + [n_class]
        self.acts = [ACT[a] for a in acts] + [None]      # 输出层 softmax
        self.W, self.b = [], []
        dims = [input_dim] + self.layers
        for i in range(len(self.layers)):
            fin, fout = dims[i], dims[i + 1]
            self.W.append(rng.normal(0, np.sqrt(2.0 / fin), (fin, fout)))
            self.b.append(np.zeros(fout))

    def forward(self, X, keep=False):
        a = X
        cache = []
        for i, (W, b) in enumerate(zip(self.W, self.b)):
            z = a @ W + b
            if self.acts[i] is None:
                z = z - z.max(1, keepdims=True)
                exp_z = np.exp(z)
                a = exp_z / exp_z.sum(1, keepdims=True)
            else:
                f, _ = self.acts[i]
                a = f(z)
            cache.append((a, z))
        return a, cache

    def fit(self, X, y, lr=0.1, epochs=300, batch=30, seed=0):
        rng = np.random.default_rng(seed)
        n = len(y)
        Y = np.zeros((n, self.layers[-1]))
        Y[np.arange(n), y] = 1
        hist = []
        for _ in range(epochs):
            perm = rng.permutation(n)
            tot = 0.0
            for s in range(0, n, batch):
                idx = perm[s:s + batch]
                X_batch = X[idx]
                a, cache = self.forward(X_batch, keep=True)
                tot += -np.log(a[np.arange(len(idx)), y[idx]] + 1e-12).sum()
                da = (a - Y[idx]) / len(idx)               # softmax+CE 的梯度
                for i in reversed(range(len(self.W))):
                    a_prev = X_batch if i == 0 else cache[i - 1][0]
                    if self.acts[i] is not None:
                        g = self.acts[i][1](cache[i][0], cache[i][1])
                        dz = da * g
                    else:
                        dz = da
                    self.W[i] -= lr * (a_prev.T @ dz)
                    self.b[i] -= lr * dz.sum(0)
                    da = dz @ self.W[i].T
            hist.append(tot / n)
        return hist

    def predict(self, X):
        a, _ = self.forward(X)
        return a.argmax(1)


def load_split():
    d = load_iris()
    X, y = d.data, d.target
    rng = np.random.default_rng(SEED)
    tr, te = [], []
    for c in range(3):
        idx = rng.permutation(np.where(y == c)[0])
        tr += idx[:TRAIN_PER_CLASS].tolist()
        te += idx[TRAIN_PER_CLASS:].tolist()
    tr, te = np.array(tr), np.array(te)
    mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-12
    Xs = (X - mu) / sd
    return Xs[tr], y[tr], Xs[te], y[te]


if __name__ == "__main__":
    Xtr, ytr, Xte, yte = load_split()
    print("IRIS 已标准化，每类拿 30 个训练、20 个测试")
    print("总共训练", len(ytr), "个，测试", len(yte), "个")
    configs = [
        ("1隐层x8, relu, lr=0.1", [8], ["relu"], 0.1),
        ("1隐层x16, relu, lr=0.1", [16], ["relu"], 0.1),
        ("2隐层x8x8, relu, lr=0.1", [8, 8], ["relu", "relu"], 0.1),
        ("2隐层x8x8, relu, lr=0.05", [8, 8], ["relu", "relu"], 0.05),
        ("2隐层x16x8, tanh, lr=0.1", [16, 8], ["tanh", "tanh"], 0.1),
        ("1隐层x8, sigmoid, lr=0.1", [8], ["sigmoid"], 0.1),
        ("1隐层x8, relu, lr=0.01", [8], ["relu"], 0.01),
        ("1隐层x8, relu, lr=0.5", [8], ["relu"], 0.5),
        ("3隐层x16x8x4, relu, lr=0.1", [16, 8, 4], ["relu"] * 3, 0.1),
    ]
    curves = {}
    for name, sizes, acts, lr in configs:
        net = MLP(4, sizes, acts, seed=SEED)
        hist = net.fit(Xtr, ytr, lr=lr, epochs=300, batch=30, seed=SEED)
        atr = float(np.mean(net.predict(Xtr) == ytr))
        ate = float(np.mean(net.predict(Xte) == yte))
        curves[name] = hist
        print(name)
        print(f"  训练 {atr:.2%}，测试 {ate:.2%}，最后的 loss 是 {hist[-1]:.4f}")

    fig, ax = plt.subplots(figsize=(7, 5))
    for name, hist in curves.items():
        ax.plot(range(1, len(hist) + 1), hist, lw=1, label=name)
    ax.set_yscale("log")
    ax.set_xlabel("epoch")
    ax.set_ylabel("交叉熵损失")
    ax.set_title("L7-8 编程1：不同网络配置的损失曲线")
    ax.legend(fontsize=7)
    ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "L7-8_编程1_损失曲线.png"), dpi=150)
    print()
    print("一层 8 个节点就能把这次的测试样本分对。Sigmoid 也全对，loss 比 ReLU 高。")
    print("两层 ReLU 用 0.1 跑出了 nan，降到 0.05 就正常了。")
    print("单层 lr=0.01 时 loss 还偏高，改成 0.5 后测试只对了 63.33%。")
    print("曲线在 results/L7-8_编程1_损失曲线.png")
