"""生成两类二维高斯样本，打乱后切分训练集和测试集。"""

import numpy as np


def make_data(m1, m2, n_per=200, test_frac=0.2, seed=0, cov_scale=1.0):
    rng = np.random.default_rng(seed)
    covariance = cov_scale * np.eye(2)
    positive = rng.multivariate_normal(m1, covariance, n_per)
    negative = rng.multivariate_normal(m2, covariance, n_per)
    X = np.vstack([positive, negative])
    y = np.r_[np.ones(n_per), -np.ones(n_per)]

    order = rng.permutation(len(y))
    n_test = int(round(len(y) * test_frac))
    test, train = order[:n_test], order[n_test:]
    return X[train], y[train], X[test], y[test]
