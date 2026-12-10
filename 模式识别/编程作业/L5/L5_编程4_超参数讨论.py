"""L5 编程4：改 C、核参数、样本数、分布，看正确率和支撑向量个数的变化。"""

import numpy as np

from L5_编程1_三种SVM实现 import dual_svm
from L5_编程2_高斯数据实验 import make_data


def bench(tag, C=1.0, gamma=0.1, degree=4, n_per=200, cov=1.0, m1=None, m2=None):
    m1 = m1 or [-5., 0.]
    m2 = m2 or [0., 5.]
    X_train, y_train, X_test, y_test = make_data(m1, m2, n_per=n_per, cov_scale=cov)
    cells = [tag]
    for name, kw in (("Dual", dict(kernel="linear")),
                     ("Poly%d" % degree, dict(kernel="poly", degree=degree)),
                     ("RBF(g=%.3f)" % gamma, dict(kernel="rbf", gamma=gamma))):
        r = dual_svm(X_train, y_train, C=C, **kw)
        cells.append("%.1f/%.1f, SV=%d"
                     % (100 * np.mean(np.sign(r["decision"](X_train)) == y_train),
                        100 * np.mean(np.sign(r["decision"](X_test)) == y_test),
                        len(r["sv"])))
    print("%-26s | Dual: %-16s | %-16s | %s" % tuple(cells))


if __name__ == "__main__":
    head = "%-26s | %-24s | %-24s | %s" % ("配置", "Dual 训/测, SV数", "Poly4 训/测, SV数", "RBF 训/测, SV数")
    print(head)
    print("-" * len(head))
    for C in (0.01, 0.1, 1, 10, 100):
        bench("C=%g" % C, C=C)
    print()
    for g in (0.001, 0.01, 0.1, 1):
        bench("rbf gamma=%g" % g, gamma=g)
    print()
    for d in (2, 4, 6):
        bench("poly degree=%d" % d, degree=d)
    print()
    for n in (50, 200, 800):
        bench("每类样本=%d" % n, n_per=n)
    print()
    for c in (1, 4):
        bench("协方差=%d*I" % c, cov=float(c))
    bench("均值重叠([3,0],[0,3])", m1=[3., 0.], m2=[0., 3.])
    print("讨论：C 小 -> 软间隔宽、支撑向量多；C 大 -> 接近硬间隔、SV 少。gamma 过小或"
          "过大都会让 RBF 的 SV 变多；本题两类离得远，正确率对这些参数不敏感，"
          "重叠数据（协方差 4*I、均值 [3,0]/[0,3]）下高次核的过拟合才体现出来。")
