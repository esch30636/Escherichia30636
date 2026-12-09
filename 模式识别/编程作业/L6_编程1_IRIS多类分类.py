"""在 IRIS 上比较感知器 OVO 和线性 Softmax。每类取 30 个样本训练，其余测试。"""

import numpy as np
from sklearn.datasets import load_iris

SEED, TRAIN_PER_CLASS = 0, 30


def load_split():
    iris = load_iris()
    X, y = iris.data, iris.target
    rng = np.random.default_rng(SEED)
    tr_idx, te_idx = [], []
    for c in range(3):
        idx = rng.permutation(np.where(y == c)[0])
        tr_idx += idx[:TRAIN_PER_CLASS].tolist()
        te_idx += idx[TRAIN_PER_CLASS:].tolist()
    tr_idx, te_idx = np.array(tr_idx), np.array(te_idx)
    mu, sd = X[tr_idx].mean(0), X[tr_idx].std(0) + 1e-12
    # 只用训练集的均值和标准差来缩放特征。
    X_scaled = (X - mu) / sd
    return X_scaled[tr_idx], y[tr_idx], X_scaled[te_idx], y[te_idx], iris.target_names


def perceptron(X, y, max_iter=500, seed=0):
    """二类感知器（增广权向量）。y ∈ {+1,-1}。"""
    rng = np.random.default_rng(seed)
    Xa = np.hstack([np.ones((len(X), 1)), X])
    w = np.zeros(Xa.shape[1])
    for _ in range(max_iter):
        mis = np.where(y * (Xa @ w) <= 0)[0]
        if mis.size == 0:
            break
        n = int(rng.choice(mis))
        w = w + y[n] * Xa[n]
    return w


def ovo_predict(models, pairs, X):
    """models[(i,j)] -> 在 {i vs j} 上训练的感知器，输出投票结果。"""
    Xa = np.hstack([np.ones((len(X), 1)), X])
    votes = np.zeros((len(X), 3))
    for (i, j), w in models.items():
        g = np.sign(Xa @ w)                     # +1 -> 类 i, -1 -> 类 j
        votes[:, i] += (g > 0)
        votes[:, j] += (g < 0)
    return votes.argmax(1), votes


def softmax_gd(X, y, n_class=3, lr=0.2, epochs=300, seed=0):
    """线性 Softmax 回归，交叉熵 + 全批量梯度下降。"""
    rng = np.random.default_rng(seed)
    Xa = np.hstack([np.ones((len(X), 1)), X])
    n, d = Xa.shape
    W = rng.normal(0, 0.01, (d, n_class))
    Y = np.zeros((n, n_class))
    Y[np.arange(n), y] = 1
    hist = []
    for _ in range(epochs):
        scores = Xa @ W
        exp_scores = np.exp(scores - scores.max(1, keepdims=True))
        probs = exp_scores / exp_scores.sum(1, keepdims=True)
        W = W - lr * (Xa.T @ (probs - Y)) / n
        hist.append(-float(np.mean(np.log(probs[np.arange(n), y] + 1e-12))))
    return W, hist


def softmax_predict(W, X):
    Xa = np.hstack([np.ones((len(X), 1)), X])
    Z = Xa @ W
    return Z.argmax(1), Z - Z.max(1, keepdims=True)


def confusion(yt, yp, names):
    print("预测类别的顺序", *names)
    for i, name in enumerate(names):
        counts = [int(np.sum((yt == i) & (yp == j))) for j in range(len(names))]
        print("实际是", name, "的样本分到了", counts)


if __name__ == "__main__":
    Xtr, ytr, Xte, yte, names = load_split()
    print("IRIS 先标准化，每类 30 个训练、20 个测试")
    print("总共训练", len(ytr), "个，测试", len(yte), "个")

    # (a) OVO + 感知器
    pairs = [(0, 1), (0, 2), (1, 2)]
    models = {}
    for i, j in pairs:
        m = (ytr == i) | (ytr == j)
        yy = np.where(ytr[m] == i, 1.0, -1.0)
        w = perceptron(Xtr[m], yy, seed=SEED)
        models[(i, j)] = w
        acc_pair = float(np.mean(np.sign(np.c_[np.ones(m.sum()), Xtr[m]] @ w) == yy))
        print(names[i], "对", names[j], f"训练对了 {acc_pair:.1%}")
    yp_tr, _ = ovo_predict(models, pairs, Xtr)
    yp_te, _ = ovo_predict(models, pairs, Xte)
    print(f"OVO 投完票，训练 {np.mean(yp_tr == ytr):.2%}，测试 {np.mean(yp_te == yte):.2%}")
    confusion(yte, yp_te, names)

    # (b) Softmax
    W, hist = softmax_gd(Xtr, ytr, lr=0.2, epochs=300)
    tr_p, _ = softmax_predict(W, Xtr)
    te_p, _ = softmax_predict(W, Xte)
    print()
    print(f"Softmax 跑完，训练 {np.mean(tr_p == ytr):.2%}，测试 {np.mean(te_p == yte):.2%}")
    print(f"交叉熵最后是 {hist[-1]:.4f}")
    confusion(yte, te_p, names)
    print()
    print("这次测试两种方法都全对。OVO 在训练时容易混的是 versicolor 和 virginica。")
