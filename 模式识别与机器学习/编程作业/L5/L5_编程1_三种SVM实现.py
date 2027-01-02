"""L5 编程1：用二次规划实现 Primal-SVM、Dual-SVM、Kernel-SVM。"""

import numpy as np
from cvxopt import matrix, solvers

solvers.options["show_progress"] = False
TOL = 1e-6


def kernel_matrix(X1, X2, kind="linear", degree=4, coef0=1.0, gamma=0.1):
    if kind == "linear":
        return X1 @ X2.T
    if kind == "poly":
        return (X1 @ X2.T + coef0) ** degree
    if kind == "rbf":
        d = ((X1 ** 2).sum(1)[:, None] + (X2 ** 2).sum(1)[None, :] - 2 * X1 @ X2.T)
        return np.exp(-gamma * np.clip(d, 0, None))
    raise ValueError(kind)


def primal_svm(X, y, C=1.0):
    # 变量 z = (w, b, xi)，min 0.5||w||^2 + C*sum(xi)
    n, d = X.shape
    P = matrix(np.diag([1.] * d + [0.] + [0.] * n))
    q = matrix([0.] * d + [0.] + [C] * n)
    G_rows, h_rows = [], []
    for i in range(n):                      # 约束 -y_i*(w·x_i+b) - xi_i <= -1
        row = [0.] * (d + 1 + n)
        row[:d] = (-y[i] * X[i]).tolist()
        row[d] = -y[i]
        row[d + 1 + i] = -1.
        G_rows.append(row)
        h_rows.append(-1.)
    for i in range(n):                      # 约束 -xi_i <= 0
        row = [0.] * (d + 1 + n)
        row[d + 1 + i] = -1.
        G_rows.append(row)
        h_rows.append(0.)
    G = matrix(np.ascontiguousarray(np.array(G_rows, dtype=float)))
    h = matrix(np.ascontiguousarray(np.array(h_rows, dtype=float)))
    sol = solvers.qp(P, q, G, h)
    z = np.array(sol["x"]).ravel()
    w, b = z[:d], z[d]
    return dict(w=w, b=float(b), alpha=None, predict=lambda Xt: np.sign(Xt @ w + b))


def dual_svm(X, y, C=1.0, kernel="linear", degree=4, coef0=1.0, gamma=0.1):
    # 变量 alpha，min 0.5*alpha'Q alpha - sum(alpha)，s.t. y'alpha=0, 0<=alpha<=C
    n = len(X)
    K = kernel_matrix(X, X, kernel, degree, coef0, gamma)
    Q = (y[:, None] * y[None, :]) * K
    P = matrix(Q)
    q = matrix(-np.ones(n))
    G = matrix(np.vstack([-np.eye(n), np.eye(n)]))
    h = matrix(np.r_[np.zeros(n), np.full(n, C)])
    A = matrix(y.reshape(1, n))
    b_eq = matrix(0.0, (1, 1))
    sol = solvers.qp(P, q, G, h, A, b_eq)
    alpha = np.clip(np.array(sol["x"]).ravel(), 0, C)

    sv = np.where(alpha > TOL)[0]
    w = (alpha[sv] * y[sv]) @ X[sv] if kernel == "linear" else None
    free = np.where((alpha > 1e-4) & (alpha < C - 1e-4))[0]
    if len(free):
        b = float(np.mean(y[free] - (alpha * y) @ K[:, free]))
    elif len(sv):
        b = float(np.mean(y[sv] - (alpha * y) @ K[:, sv]))
    else:
        b = 0.0

    def decision(Xt):
        Kt = kernel_matrix(Xt, X, kernel, degree, coef0, gamma)
        return Kt @ (alpha * y) + b

    return dict(w=w, b=b, alpha=alpha, sv=sv,
                predict=lambda Xt: np.sign(decision(Xt)), decision=decision)


if __name__ == "__main__":
    rng = np.random.default_rng(0)
    X1 = rng.multivariate_normal([-2., -2.], np.eye(2), 40)
    X2 = rng.multivariate_normal([2., 2.], np.eye(2), 40)
    X = np.vstack([X1, X2])
    y = np.r_[np.ones(40), -np.ones(40)]

    r = primal_svm(X, y)
    print("Primal-SVM: w =", np.round(r["w"], 4), "b = %.4f | 训练 %.1f%%"
          % (r["b"], 100 * np.mean(r["predict"](X) == y)))
    for kind, kw in (("linear", {}), ("poly", dict(degree=4)), ("rbf", dict(gamma=0.1))):
        r = dual_svm(X, y, kernel=kind, **kw)
        print("%-9s SVM: 支撑向量 %d 个 %s | 训练 %.1f%%"
              % (kind, len(r["sv"]), r["sv"].tolist(), 100 * np.mean(r["predict"](X) == y)))
