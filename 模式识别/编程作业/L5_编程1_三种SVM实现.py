"""求解 SVM 的原问题和对偶问题，对偶形式可换用多项式核或 RBF 核。"""

import numpy as np

try:
    from cvxopt import matrix, solvers
    solvers.options["show_progress"] = False
    HAS_CVXOPT = True
except Exception:                                       # pragma: no cover
    HAS_CVXOPT = False
    from scipy.optimize import minimize

TOL = 1e-6


def kernel_matrix(X1, X2, kind="linear", degree=4, coef0=1.0, gamma=0.1):
    if kind == "linear":
        return X1 @ X2.T
    if kind == "poly":
        return (X1 @ X2.T + coef0) ** degree
    if kind == "rbf":
        d = ((X1 ** 2).sum(1)[:, None] + (X2 ** 2).sum(1)[None, :]
             - 2 * X1 @ X2.T)
        return np.exp(-gamma * np.clip(d, 0, None))
    raise ValueError(kind)


def primal_svm(X, y, C=1.0):
    n, d = X.shape
    if HAS_CVXOPT:
        # 变量依次为 w、b、各样本的松弛量。
        P = matrix(np.diag([1.] * d + [0.] + [0.] * n))
        q = matrix([0.] * d + [0.] + [C] * n)
        G_rows, h_rows = [], []
        for i in range(n):                              # -y(x·w+b) - xi <= -1
            r = [0.] * (d + 1 + n)
            r[:d] = (-y[i] * X[i]).tolist()
            r[d] = -y[i]
            r[d + 1 + i] = -1.
            G_rows.append(r)
            h_rows.append(-1.)
        for i in range(n):                              # -xi <= 0
            r = [0.] * (d + 1 + n)
            r[d + 1 + i] = -1.
            G_rows.append(r)
            h_rows.append(0.)
        # cvxopt 把嵌套列表当作列读，先转成二维数组以保留行顺序。
        G = matrix(np.ascontiguousarray(np.array(G_rows, dtype=float)))
        h = matrix(np.ascontiguousarray(np.array(h_rows, dtype=float)))
        sol = solvers.qp(P, q, G, h)
        z = np.array(sol["x"]).ravel()
        w, b = z[:d], z[d]
    else:                                               # hinge + L2 无约束形式
        from scipy.optimize import minimize as _min
        Xa = np.hstack([X, np.ones((n, 1))])

        def obj(v):
            wv, bv = v[:d], v[d]
            hinge = np.clip(1 - y * (Xa @ v), 0, None)
            return 0.5 * wv @ wv + C * hinge.sum(), \
                np.r_[wv - C * ((y * (hinge > 0)) @ Xa), -C * (y * (hinge > 0)).sum()]
        r = _min(obj, np.zeros(d + 1), jac=True, method="L-BFGS-B")
        w, b = r.x[:d], r.x[d]
    return dict(w=w, b=float(b), alpha=None,
                predict=lambda Xt: np.sign(Xt @ w + b))


def dual_svm(X, y, C=1.0, kernel="linear", degree=4, coef0=1.0, gamma=0.1):
    n = len(X)
    K = kernel_matrix(X, X, kernel, degree, coef0, gamma)
    Q = (y[:, None] * y[None, :]) * K
    if HAS_CVXOPT:
        P = matrix(Q)
        q = matrix(-np.ones(n))
        G = matrix(np.vstack([-np.eye(n), np.eye(n)]))
        h = matrix(np.r_[np.zeros(n), np.full(n, C)])
        A = matrix(y.reshape(1, n))
        b = matrix(0.0, (1, 1))
        sol = solvers.qp(P, q, G, h, A, b)
        alpha = np.array(sol["x"]).ravel()
    else:
        def obj(a):
            return 0.5 * a @ Q @ a - a.sum(), Q @ a - 1.0
        r = minimize(obj, np.zeros(n), jac=True, method="SLSQP",
                     bounds=[(0, C)] * n,
                     constraints=[{"type": "eq", "fun": lambda a: y @ a,
                                   "jac": lambda a: y}],
                     options=dict(maxiter=500, ftol=1e-8))
        alpha = r.x
    alpha = np.clip(alpha, 0, C)

    sv = np.where(alpha > TOL)[0]
    if kernel == "linear":
        w = (alpha[sv] * y[sv]) @ X[sv]
    else:
        w = None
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

    def predict(Xt):
        return np.sign(decision(Xt))

    return dict(w=w, b=b, alpha=alpha, sv=sv, predict=predict, decision=decision)


if __name__ == "__main__":
    print("QP 用", "cvxopt" if HAS_CVXOPT else "scipy (SLSQP/L-BFGS-B)")
    rng = np.random.default_rng(0)
    X1 = rng.multivariate_normal([-2., -2.], np.eye(2), 40)
    X2 = rng.multivariate_normal([2., 2.], np.eye(2), 40)
    X = np.vstack([X1, X2])
    y = np.r_[np.ones(40), -np.ones(40)]

    r = primal_svm(X, y, C=1.0)
    print("Primal-SVM 的 w =", np.round(r["w"], 4), "b =", round(r["b"], 4))
    print(f"训练正确率 {np.mean(r['predict'](X) == y):.1%}")
    for k, kw in (("linear", {}), ("poly", dict(degree=4)), ("rbf", dict(gamma=0.1))):
        r = dual_svm(X, y, C=1.0, kernel=k, **kw)
        print("Dual-SVM" if k == "linear" else "Kernel-SVM " + k)
        print("b =", round(r["b"], 4), f"，训练正确率 {np.mean(r['predict'](X) == y):.1%}")
        print("支撑向量有", len(r["sv"]), "个，下标是", r["sv"].tolist())
